# 🎬 Taints, Tolerations, Cordon aur Drain — Manuscript

> **Source:** [29-Taint, Toleration, Drain, Cordon, Uncordon.md](<../29-Taint, Toleration, Drain, Cordon, Uncordon.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Machhar bhagane ke liye aap kya lagate ho? Spray! Machhar door. Par agar kisi machhar par spray ka asar hi na ho, toh? Wo aaram se baith jayega.

Kubernetes mein node par "spray" lagta hai, use kehte hain **Taint**. Aur jis Pod par asar nahi hota, uske paas hai **Toleration**. Aaj ye game samjhenge, aur saath mein node ko repair ke liye khaali karna bhi.

## 💡 Core Concept (What)

- **Taint**, node par: "Door raho!"
- **Toleration**, Pod par: "Mujhe farak nahi padta."
- **Cordon:** naye mehmaan band.
- **Drain:** purane mehmaan bhi bahar.
- **Uncordon:** darwaza phir khula.

> 🖥️ **Screen:** [29-taint-toleration.gif](../images/29-taint-toleration.gif)

Ek line yaad rakho: **toleration ijaazat hai, nyota nahi.** Pod wahan ja *sakta* hai, *jayega hi*, ye pakka nahi. Pakka karna ho toh saath mein node affinity.

## 🤔 Why

- GPU node mehnga hai, sirf ML Pods wahan jaayein.
- Control plane par aam Pods na jaayein.
- Kharab node se Pods khud hat jaayein.
- Patching bina downtime ho.

## 🧬 Variations: Spray ki teen strength

- **`NoSchedule`:** naye Pods mana. Purane chalte rahenge.
- **`PreferNoSchedule`:** halka spray. Koshish karega na aaye, majboori mein aa jayega.
- **`NoExecute`:** sabse strong. Naye mana, aur jo baithe hain unhe bhi **nikaalo**.

## 🏗️ Architecture / Deep Dive

### 1. Taint lagao, dekho, hatao

```bash
kubectl taint nodes <node-name> <key>=<value>:<taint-effect>

# Example
kubectl taint node node01 spray=mortein:NoSchedule

# Dekho
kubectl describe node node01
kubectl describe node node01 | grep -i taint

# Hatao: end mein minus
kubectl taint node node01 spray=mortein:NoSchedule-
```

Wo chhota sa `-` sab kuch hai. Lagaana aur hatana, dono same command, bas minus ka fark.

⚠️ `NoExecute` lagate hi Pods nikalne lagte hain. Production mein do baar socho.

### 2. Control plane ka taint

Kabhi socha aapke Pods control plane par kyun nahi jaate? Uspar pehle se taint hai! Single node lab mein use hatana padta hai:

```bash
kubectl describe node Node01
kubectl describe node Node01 | grep -i taint

# Purane clusters
kubectl taint node controlplane node-role.kubernetes.io/master:NoSchedule-

# Naye clusters
kubectl taint node controlplane node-role.kubernetes.io/control-plane:NoSchedule-
```

`master` wala naam purana hai, naye versions mein sirf `control-plane`. Pehle `describe` se dekho, phir hatao. ⚠️ Sirf lab mein, production mein nahi.

### 3. Toleration ka YAML

Pehle template banao:

```bash
# ⚠️ Ye Pod bana bhi dega!
kubectl run bee --image=nginx -o yaml > mypod.yaml

# Ye sirf YAML dega
kubectl run bee --image=nginx --dry-run=client -o yaml
kubectl run bee --image=nginx --dry-run=client -o yaml > bee.yml

vi mypod.yaml
```

`--dry-run=client` ko dost bana lo, exam mein bohot time bachega.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: bee
  labels:
    run: bee
spec:
  containers:
  - name: bee
    image: nginx
  tolerations:
  - key: "spray"
    operator: "Equal"
    value: "mortein"
    effect: "NoSchedule"
```

`tolerations` ki list `spec` ke andar, `containers` ke barabar. Taint mein jo likha tha, wahi yahan: key, value, effect.

### 4. Equal vs Exists

- **`Equal`**, default: key aur value dono match.
- **`Exists`**: sirf key kaafi, value likhni hi nahi.

### 5. Do errors jo sabko aate hain

**Error 1:** `effect must be 'NoExecute' when tolerationSeconds is set`

`tolerationSeconds` ka matlab: "itni der ruk kar niklunga." Nikaalne ka kaam sirf `NoExecute` karta hai. Toh sirf usi ke saath:

```yaml
tolerations:
- key: "spray"
  operator: "Equal"
  value: "mortein"
  effect: "NoExecute"
  tolerationSeconds: 3600
```

Taint lagne ke baad 3600 second, yaani ek ghanta, phir bahar.

**Error 2:** `value must be empty when operator is 'Exists'`

`Exists` bola toh value mat do. Ya value do toh `Equal` bolo:

```yaml
# Option A
- key: "spray"
  operator: "Exists"
  effect: "NoSchedule"

# Option B
- key: "spray"
  operator: "Equal"
  value: "mortein"
  effect: "NoSchedule"
```

### 6. Superman toleration

```yaml
tolerations:
- operator: "Exists"
```

Na key, na effect. **Har** taint se immune! Sirf un DaemonSets ke liye jo sach mein har node par chahiye. ⚠️ Normal app mein mat lagana, drain ke time bhi musibat karega.

**Real example:** monitoring agent, control plane par bhi:

```yaml
      tolerations:
      - key: "node-role.kubernetes.io/control-plane"
        operator: "Exists"
        effect: "NoSchedule"
      - key: "node-role.kubernetes.io/master"
        operator: "Exists"
        effect: "NoSchedule"
```

Ye `node-monitor` DaemonSet ke Pod template mein jaata hai. Dono naam likhe, taaki purane aur naye dono clusters mein chale.

### 7. Ek node, do taints

```bash
kubectl taint node node01 spray=mortein:NoSchedule
kubectl taint node node01 env=prod:NoExecute
```

Pod ko **dono** jhelne padenge:

```yaml
tolerations:
- key: "spray"
  operator: "Equal"
  value: "mortein"
  effect: "NoSchedule"
- key: "env"
  operator: "Equal"
  value: "prod"
  effect: "NoExecute"
  tolerationSeconds: 300
```

🗣️ Pod sirf `spray` tolerate karta hai, `env` nahi. Kya node01 par jayega? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi. Har taint ka jawab chahiye.

### 8. Node ki servicing: Cordon, Drain, Uncordon

> 🖥️ **Screen:** [29-drain-uncordon.gif](../images/29-drain-uncordon.gif)

Hotel ka floor renovate karna hai. Pehle booking band, phir mehmaan doosre floor par, kaam karo, phir booking chalu.

**Cordon: booking band**

```bash
kubectl cordon <node-name>
kubectl get nodes
```

Status `Ready,SchedulingDisabled`. Purane Pods chalte rahenge.

**Drain: mehmaan shift karo**

```bash
kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data
```

Drain khud pehle cordon karta hai. Phir Pods ko pyaar se nikaalta hai, PodDisruptionBudget ki izzat karte hue. PDB matlab: "kam se kam itne Pods chalte rehne chahiye."

Flags:

- `--ignore-daemonsets`: DaemonSet ke Pods chhod do, wo toh har node par rehte hi hain.
- `--delete-emptydir-data`: ⚠️ emptyDir ka data jayega, main maanta hoon.
- `--force`: ⚠️ akele Pods, jinka koi controller nahi, **hamesha ke liye** delete.
- `--grace-period=<seconds>`: band hone ka kitna time.

**Poora maintenance flow:**

```bash
kubectl drain node01 --ignore-daemonsets --delete-emptydir-data --force
# yahan patching, kubelet upgrade ya reboot
kubectl uncordon node01
```

`--force` aadat mat banao. Pehle bina iske chalao, dekho kaun rok raha hai.

**Uncordon: booking chalu**

```bash
kubectl uncordon <node-name>
```

Purane Pods wapas **nahi** aate. Mehmaan doosre floor par khush hain. Sirf naye Pods yahan aa sakte hain.

### 9. Kab kya?

- Thodi der ki repair: cordon, drain, uncordon.
- Node hamesha ke liye kisi khaas kaam ka, jaise GPU: taint aur toleration.
- Control plane ki suraksha: default taint.
- Kharab node se Pods hatana: Kubernetes khud `NoExecute` taint lagata hai.

### 10. Kubernetes ke apne taints

> 🖥️ **Screen:** list dikhao

Ye do `NoExecute` hain, yaani Pods nikalte hain:

- `node.kubernetes.io/not-ready`
- `node.kubernetes.io/unreachable`

Aur ye `NoSchedule` hain, yaani sirf naye Pods mana:

- `node.kubernetes.io/memory-pressure`
- `node.kubernetes.io/disk-pressure`
- `node.kubernetes.io/pid-pressure`
- `node.kubernetes.io/network-unavailable`
- `node.kubernetes.io/unschedulable`, jo cordon se lagta hai

> 🎤 **Cue:** Note saaton ko `NoExecute` kehta hai. Sahi baat upar wali hai. Memory ya disk pressure mein eviction kubelet khud karta hai, taint nahi.

Node band hua toh Pods turant kyun nahi hat te? Har Pod mein by default 300 second ki toleration hoti hai. 5 minute ka wait, taaki chhoti network problem par bhagdad na mache.

## 💻 Practical / Terminal Touch

Kam se kam do nodes ka lab cluster chahiye, jaise `minikube start --nodes 3 -p lab`:

```bash
kubectl create deployment web --image=nginx --replicas=4
kubectl get pods -o wide

kubectl cordon <node-name>
kubectl get nodes
kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data
kubectl get pods -o wide

kubectl uncordon <node-name>
kubectl get pods -o wide
kubectl delete deployment web
```

Expected result: drain ke baad saare `web` Pods doosre nodes par. Uncordon ke baad bhi wahin. Koi wapas nahi aaya!

## 🎯 Summary & Outro

Quick recap question: cordon aur drain mein kya fark hai? Type in the chat!

> 🎤 **Cue:** Answer: cordon sirf naye Pods rokta hai, drain purane bhi hatata hai.

Aaj humne taints, tolerations, do common errors aur node maintenance cover kar liya hai.

**Achha admin wo hai jo server reboot kare, aur kisi customer ko pata bhi na chale.**

Agle video mein security: Pod apni pehchaan kaise saabit karta hai? ServiceAccounts. Subscribe, milte hain!
