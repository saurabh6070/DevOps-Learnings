# 🎬 Kubernetes Objects Management: Command, Args aur JSONPath Magic — Manuscript

> **Source:** [09-Kubernetes-Objects-Management.md](../09-Kubernetes-Objects-Management.md)
> **Pehle dekho:** [Introduction Part 1](01-Introduction-Part-1.md) (spec, status, YAML, management ke tareeke) aur [Part 2](01-Introduction-Part-2.md) (labels, namespaces, finalizers). Ye episode unka fast revision aur nayi cheezein hai.

## 🎬 Hook

Hey everyone! Welcome to my channel. Flipkart par aap phone dhoondte ho. Filter lagate ho: 8 GB RAM, 20 hazaar se kam, rating ke hisaab se sort. Do second mein perfect list!

Ab yahi sawaal Kubernetes se: "Mere 50 nodes mein kiske paas kitne CPU hain?" Zyadatar log 50 baar `describe` karte hain. Aaj ke baad aap ek line mein kar doge.

## 💡 Core Concept (What)

Kubernetes mein sab kuch ek **object** hai, aur har object ek JSON document hai. `kubectl get` jo table dikhata hai, wo sirf trailer hai. Poori film JSON mein hoti hai.

Aaj ki analogy: **ek bank ka record room**. Har object ek file hai. Label us file ka tag hai. Aur **JSONPath** wo clerk hai, jo seedha page 7, line 3 nikaal kar de deta hai.

## 🤔 Why

- Scripts ko table nahi, exact value chahiye.
- Bade cluster mein aankh se dhoondna namumkin hai.
- CKA exam mein JSONPath aur custom columns ke sawaal aate hain.

## 🧬 Variations: Do approaches

- **Imperative:** command do, kaam ho jaye. `kubectl create deployment nginx --image=nginx` banata hai, `kubectl scale deployment nginx --replicas=3` ginti badalta hai, `kubectl expose deployment nginx --port=80 --type=NodePort` Service banata hai, `kubectl delete deployment nginx` hatata hai. File ke saath: `kubectl create -f nginx.yaml`, `kubectl replace -f nginx.yaml`, `kubectl delete -f nginx.yaml`.
- **Declarative:** YAML do, Kubernetes khud samjhe. `kubectl diff -f configs/`, `kubectl apply -f configs/`, aur andar ke folders ke liye `kubectl apply -R -f configs/`.

Seekhne ke liye pehla, production ke liye doosra.

## 🏗️ Architecture / Deep Dive

### 1. Fast revision: 60 second

> 🎤 **Cue:** Ye rapid-fire hai. Screen par points aane do.

- Har object mein **spec** aapki chahat, **status** asliyat.
- Char fields: `apiVersion`, `kind`, `metadata`, `spec`.
- Apply: `kubectl apply -f deployment.yaml`. Validation: `--validate=true` ya `--validate=warn`.
- Bhool gaye? `kubectl api-resources`, `kubectl api-versions`, `kubectl explain deployment.spec`.

> 🖥️ **Screen:** [01-kubectl-apply-flow.gif](../images/01-kubectl-apply-flow.gif)

### 2. Command aur Args: Container ko bolo kya chalana hai

Image ke andar ek default command hoti hai. Use badalna ho toh `command` aur `args` use karte hain.

Dockerfile yaad hai? Mapping simple hai:

- `command` Dockerfile ka **ENTRYPOINT** badalta hai.
- `args` Dockerfile ka **CMD** badalta hai.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: test
spec:
  containers:
  - name: test
    image: ubuntu
    command: [ "sleep" ]
    args: [ "5000" ]
```

Yahi cheez do aur tareekon se likh sakte ho. Ek line mein: `command: [ "sleep","5000" ]`. Ya list bana kar:

```yaml
    command:
    - "sleep"
    - "5000"
```

Teeno same hain. Par ye galat hai:

```yaml
    command: [ "sleep 5000" ]
```

🗣️ Isme kya galti hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: poora "sleep 5000" ek hi program ka naam ban gaya. Aisa koi program nahi hai, toh "executable file not found" aayega. Note mein ye example `sleeep` spelling ke saath hai, wo bhi nahi chalega.

Yaad rakhna: har word alag quotes mein. Aur number bhi quotes mein, kyunki yahan sirf strings chalti hain.

### 3. Labels par nayi tricks

Labels aur selectors aap jaante ho: `kubectl get pods -l environment=production,tier=backend`, aur set wale `in`, `notin`, aur `!`. Ab do nayi cheezein:

```bash
# Ginti chahiye, table nahi
kubectl get pods --selector 'version notin (1.0, 1.1)' --no-headers | wc -l

# Pods, Services, Deployments, jo bhi is label ke hain
kubectl get all --selector environment=production,tier=backend

# Har Pod ke labels dikhao
kubectl get pods --show-labels
```

`--selector` aur `-l` same hain. `--no-headers` upar ki heading hata deta hai, warna ginti ek zyada aayegi.

### 4. Namespaces: Default badlo

`kubectl create namespace team-alpha`, phir `kubectl run nginx --image=nginx --namespace=team-alpha`. Ye aap jaante ho. Naam yaad na ho toh help lo:

```bash
kubectl config --help
kubectl config set-context --help
kubectl config set-context --current --namespace=alpha-ns
```

⚠️ Iske baad har command `alpha-ns` par chalegi. Delete karne se pehle confirm karo ki aap kahan ho:

```bash
kubectl config view --minify | grep namespace
```

Aur `kubectl api-resources --namespaced=true` ya `false` batata hai ki kaunsi cheez namespace ke andar hoti hai.

Field selectors bhi yaad rakho: `kubectl get pods --field-selector status.phase=Running`. Pods aur Services ek saath: `kubectl get pods,services --field-selector metadata.namespace=default`.

### 5. ⭐ JSONPath: Aaj ka hero

Char steps ka formula hai:

1. Command chuno: `kubectl get pods`
2. JSON dekho: `kubectl get pods -o json`
3. Raasta banao: `.items[0].spec.containers[0].image`
4. Command mein lagao:

```bash
kubectl get pods -o=jsonpath='{ .items[0].spec.containers[0].image }'
```

Isko padho aise: items ki list, usme pehla Pod, uska spec, usme pehla container, uski image. Ginti **zero** se shuru hoti hai! Bilkul ghar ke address jaisa: sheher, mohalla, gali, makaan number.

Ab nodes par:

```bash
# Saare nodes ke naam. [*] matlab sab
kubectl get nodes -o=jsonpath='{ .items[*].metadata.name }'

# CPU architecture, jaise amd64
kubectl get nodes -o=jsonpath='{ .items[*].status.nodeInfo.architecture }'

# Kitne CPU
kubectl get nodes -o=jsonpath='{ .items[*].status.capacity.cpu }'

# Naam aur CPU saath
kubectl get nodes -o=jsonpath='{ .items[*].metadata.name } { .items[*].status.capacity.cpu }'

# Beech mein nayi line
kubectl get nodes -o=jsonpath='{ .items[*].metadata.name } { "\n" } { .items[*].status.capacity.cpu }'
```

Par isme ek dikkat hai. Pehle saare naam, phir saare CPU. Kaunsa kiska hai? Samajh nahi aata.

### 6. Loop: Har node apni line mein

```bash
kubectl get nodes -o=jsonpath='{range .items[*]} {.metadata.name} {"\t"} {.status.capacity.cpu} {"\n"} {end}'
```

`range` matlab har item ke liye. `\t` tab, `\n` nayi line. `end` loop khatam. Ab naam aur CPU saath saath!

### 7. Custom Columns: Apni table khud banao

Loop yaad nahi rehta? Koi baat nahi:

```bash
kubectl get nodes -o=custom-columns=NODE:.metadata.name
kubectl get nodes -o=custom-columns=NODE:.metadata.name,CPU:.status.capacity.cpu
```

Format hai: heading, colon, raasta. Yahan `.items[*]` **nahi** likhte, kubectl khud har row par jaata hai.

> 🎤 **Cue:** Note mein CPU ka raasta `.metadata.status.capacity.cpu` likha hai. Usse `<none>` aata hai. Sahi raasta `.status.capacity.cpu` hai. Ise live dikhao, students ko galat raaste ka output bhi samajh aayega.

### 8. Sorting

```bash
kubectl get nodes --sort-by=.metadata.name
kubectl get pods --sort-by=.metadata.creationTimestamp
```

Doosri wali meri favourite hai. Sabse naya Pod sabse neeche.

### 9. API versions, finalizers, owners, probes: Fast lane

- **API stages:** `v1` stable, `v1beta1` beta, `v1alpha1` experiment. CRD mein sirf ek version ka `storage: true`.
- **Finalizer:** delete se pehle ki safai. Atak jaye toh aakhri option, ⚠️ soch samajhkar: `kubectl patch pvc my-pvc -p '{"metadata":{"finalizers":null}}'`
- **Owner:** Deployment, ReplicaSet, Pod. Delete ka tareeka: `kubectl delete deployment nginx --cascade=foreground` ya `--cascade=orphan`.
- **Recommended labels:** `app.kubernetes.io/name`, `instance`, `version`, `component`, `part-of`, `managed-by`.

Probes ka ek line wala rule:

- **Startup:** boot ho gaya? Tab tak baaki sab ruko.
- **Liveness:** zinda hai? Nahi toh restart.
- **Readiness:** taiyaar hai? Nahi toh traffic roko.

Check karne ke tareeke HTTP GET, TCP socket aur exec command hain. Settings paanch hain: `initialDelaySeconds`, `periodSeconds`, `timeoutSeconds`, `failureThreshold`, `successThreshold`. Probes ka poora episode aa raha hai.

Aur philosophy: "Everything is an API." Isliye ek JSONPath trick har object par chalti hai!

### 10. kubectl toolkit aur autocomplete

Pehle type karna aadha karo:

```bash
source <(kubectl completion bash)
alias k=kubectl
complete -F __start_kubectl k
```

Order important hai: pehle completion load karo, phir alias, phir `k` ke liye completion. Permanent chahiye toh `~/.bashrc` mein daal do. Ab `k get po` likho aur Tab dabao!

Roz ki commands, category se:

- **Cluster:** `kubectl cluster-info`, `kubectl get nodes`, `kubectl describe node <node-name>`, `kubectl top nodes`
- **Pods:** `kubectl get pods -A`, `-n kube-system`, `-o wide`, `kubectl describe pod <pod-name>`, `kubectl logs <pod-name> -c <container>`, `kubectl exec -it <pod-name> -- /bin/bash`
- **Rollout:** `kubectl rollout status deployment/my-app`, `kubectl rollout history deployment/my-app`, `kubectl rollout undo deployment/my-app`
- **Objects:** `kubectl apply -f manifest.yaml`, `kubectl diff -f manifest.yaml`, `kubectl delete -f manifest.yaml`, `kubectl get all -n <namespace>`
- **Tags:** `kubectl label pod my-pod env=staging`, `kubectl annotate pod my-pod owner=team-a`

## 💻 Practical / Terminal Touch

Task: har Pod ka naam, uska node aur uski image, ek table mein.

```bash
kubectl run test --image=nginx
kubectl get pods -o=custom-columns=POD:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[*].image
kubectl delete pod test
```

Expected result: teen columns, aur `test` ke saamne `nginx`. zsh use kar rahe ho toh `custom-columns=...` wale hisse ko single quotes mein daalna, warna `[*]` par error aayega.

## 🎯 Summary & Outro

Quick recap question: custom-columns mein `.items[*]` likhte hain ya nahi? Type in the chat!

> 🎤 **Cue:** Answer: nahi.

Aaj humne command aur args, label tricks, JSONPath, custom columns, sorting aur autocomplete cover kar liya hai.

**Data toh cluster ke paas hamesha tha. Aaj aapne sahi sawaal poochna seekh liya.**

Agle video mein containers ki duniya: init containers aur sidecars. Like, subscribe, milte hain!
