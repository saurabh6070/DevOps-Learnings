# 🎬 RBAC: Kaun, Kya, Kahan — Manuscript

> **Source:** [31-RBAC-Roles, ClusterRoles, Bindings.md](<../31-RBAC-Roles, ClusterRoles, Bindings.md>)
> **Pehle dekho:** [30-ServiceAccounts-and-Tokens.md](<30-ServiceAccounts-and-Tokens.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Office mein pehla din. Aapka ID card main gate kholta hai, apna floor kholta hai. Server room par lagaya? Beep! Laal light. Access denied.

Kisi ne aapke card mein likha hai ki kaunsa darwaza khulega. Kubernetes mein yahi system hai **RBAC**: Role-Based Access Control.

## 💡 Core Concept (What)

Bas teen sawaal:

- **Kaun?** Subject: User, Group, ya ServiceAccount.
- **Kya?** Role: kaunse kaam, kin cheezon par.
- **Dono ko kaun jodta hai?** Binding.

Office analogy mein: aap employee ho, "Developer access" ek Role hai, aur HR ka form jo aapko ye access deta hai wo Binding hai.

> 🖥️ **Screen:** [31-rbac-objects.png](../images/31-rbac-objects.png)

Role akela bekaar. Binding akeli bekaar. Dono milkar kaam karte hain.

## 🤔 Why

- Intern galti se production delete na kar de.
- App hack hui, toh nuksaan utna hi jitni permission.
- Audit mein jawab: kaun kya kar sakta hai.

RBAC mein "deny" rule hota hi nahi! Sab kuch pehle se band hai, aap sirf kholte ho.

## 🧬 Variations: Chaar objects

- **Role:** ek namespace ke andar. Ek floor ka access.
- **ClusterRole:** poore cluster ke liye. Poori building ka.
- **RoleBinding:** ek namespace mein deta hai.
- **ClusterRoleBinding:** har jagah deta hai.

## 🏗️ Architecture / Deep Dive

### 1. Kuch cheezein dekho

```bash
kubectl get sa kube-scheduler -n kube-system
kubectl get sa myscheduler -n kube-system
kubectl get clusterrolebinding
```

Ye ek custom scheduler lab se hain. `myscheduler` aapke cluster mein tabhi milega jab aapne banaya ho. Usi lab mein config file se ConfigMap banta hai:

```bash
kubectl create configmap my-scheduler-config --from-file=/root/my-scheduler-config.yaml -n kube-system
kubectl get cm my-scheduler-config -n kube-system
```

Aur `clusterrolebinding` ki list mein aapko bohot saare `system:` wale naam dikhenge. ⚠️ Unhe mat chhedna, cluster ke apne hain.

### 2. Naya namespace, kya milta hai?

- Role: **ek bhi nahi**.
- ServiceAccount: `default` khud ban jaata hai.

```bash
kubectl get sa -n my-namespace
```

`SECRETS` column mein 0 dikhega, naye versions mein ye normal hai.

Ek confusion door karo: note padhkar lagta hai ki namespace ka har kaam `default` account se hota hai. Nahi! Jab **aap** kubectl chalate ho, toh aapki apni pehchaan jaati hai. `default` sirf un Pods ki pehchaan hai jinme aapne koi aur nahi likha.

### 3. Role: Ek floor

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  namespace: default
  name: admin-role
rules:
  - apiGroups: [""]
    resources: ["pods", "services"]
    verbs: ["get", "list", "create", "delete", "update"]
```

Rule ko sentence ki tarah padho: "Core group ke pods aur services par, get, list, create, delete, update kar sakte ho."

- `apiGroups: [""]`: khaali string matlab core group. Pods, Services, Secrets.
- Deployment chahiye? `apiGroups: ["apps"]`. Yahan sabse zyada galti hoti hai!
- `verbs`: get, list, watch, create, update, patch, delete.

### 4. ClusterRole: Poori building

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: cluster-admin-role
rules:
  - apiGroups: [""]
    resources: ["nodes"]
    verbs: ["get", "list", "watch"]
  - apiGroups: [""]
    resources: ["namespaces"]
    verbs: ["get", "list"]
```

`metadata` mein namespace nahi hai, kyunki ye kisi ek ka nahi. Nodes, namespaces, PVs kisi namespace ke andar nahi rehte, isliye unke liye ClusterRole hi chahiye.

> 🎤 **Cue:** Naam `cluster-admin-role` hai par ye sirf padh sakta hai. Asli taaqatwar built-in role `cluster-admin` hai, usse confuse mat hona.

### 5. RoleBinding

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: admin-rolebinding
  namespace: default
subjects:
  - kind: User
    name: "johndoe"
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: Role
  name: admin-role
  apiGroup: rbac.authorization.k8s.io
```

`subjects`: kisko. `roleRef`: kya. Ek trap: `roleRef` baad mein **badal nahi sakte**. Binding delete karke nayi banani padti hai.

Aur `User` naam ka koi object Kubernetes mein hota hi nahi! Naam certificate ya OIDC se aata hai.

### 6. ClusterRoleBinding

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: cluster-admin-rolebinding
subjects:
  - kind: User
    name: "adminuser"
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: cluster-admin-role
  apiGroup: rbac.authorization.k8s.io
```

`adminuser` ko har jagah. Cluster admins aur monitoring agents ke liye.

### 7. ⭐ Sabse smart combo

RoleBinding, **ClusterRole** ko bhi point kar sakti hai! Tab permission sirf us **ek namespace** mein milti hai.

Fayda? `view` aur `edit` jaise built-in ClusterRoles ek baar bane hain, har namespace mein RoleBinding se use karo. Role copy-paste nahi.

🗣️ ClusterRole + RoleBinding, namespace `dev`. Kya user `prod` dekh sakta hai? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi, sirf dev.

Yaad rakho: **binding decide karti hai kahan, role decide karta hai kya.**

### 8. Commands se fatafat

```bash
kubectl create serviceaccount my-service-account -n default

kubectl create role pod-reader --verb=get,list --resource=pods -n default

kubectl create clusterrole node-reader --verb=get,list,watch --resource=nodes

kubectl create rolebinding pod-reader-binding \
  --role=pod-reader \
  --serviceaccount=default:my-service-account \
  -n default

kubectl create clusterrolebinding cluster-admin-binding \
  --clusterrole=cluster-admin-role \
  --user=adminuser

kubectl auth can-i list pods --as=system:serviceaccount:default:my-service-account
```

CKA mein ye chhe commands ratt lo. YAML likhne se char guna fast!

### 9. End to end: SA + Role + Binding + Pod

> 🖥️ **Screen:** [31-rbac-request-check.gif](../images/31-rbac-request-check.gif)

`my-service-account`, phir `pod-reader` Role, phir `pod-reader-binding`, aur aakhir mein Pod:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-service-account
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  namespace: default
  name: pod-reader
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: pod-reader-binding
  namespace: default
subjects:
  - kind: ServiceAccount
    name: my-service-account
    namespace: default
roleRef:
  kind: Role
  name: pod-reader
  apiGroup: rbac.authorization.k8s.io
---
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  serviceAccountName: my-service-account
  containers:
    - name: nginx-container
      image: nginx
```

```bash
kubectl apply -f service-account.yaml
kubectl apply -f role.yaml
kubectl apply -f role-binding.yaml
kubectl apply -f pod.yaml

kubectl get sa my-service-account -n default
kubectl get role pod-reader -n default
kubectl get rolebinding pod-reader-binding -n default
```

Pod ne bola, "list pods." Token sahi, binding mili, Role mein `list` hai. Allowed! Phir bola, "delete." Role mein nahi. **403 Forbidden.** Beep, laal light.

### 10. Best practices

- Kam se kam permission.
- `default` SA apps ke liye nahi.
- Pehle Role aur RoleBinding, cluster wala majboori mein.
- Built-in `view`, `edit`, `admin` dobara use karo.
- `*` wildcard se bacho.
- Deploy se pehle `can-i`.
- Purani bindings hatao.

```bash
kubectl get roles,rolebindings --all-namespaces
kubectl get clusterroles,clusterrolebindings
```

⚠️ Kuch permissions dikhne mein chhoti, asar mein badi hain: `secrets` ka `list`, `pods/exec`, aur Pod `create`. Inhe soch kar do.

## 💻 Practical / Terminal Touch

```bash
kubectl create namespace dev
kubectl create sa intern -n dev
kubectl create rolebinding intern-view --clusterrole=view --serviceaccount=dev:intern -n dev

kubectl auth can-i list pods -n dev --as=system:serviceaccount:dev:intern
kubectl auth can-i delete pods -n dev --as=system:serviceaccount:dev:intern
kubectl auth can-i list pods -n default --as=system:serviceaccount:dev:intern
kubectl auth can-i list secrets -n dev --as=system:serviceaccount:dev:intern
kubectl auth can-i --list -n dev --as=system:serviceaccount:dev:intern

kubectl delete namespace dev
```

Expected result: `yes`, `no`, `no`, `no`. Aakhri secrets wala `no` dekha? Built-in `view` jaan bujhkar Secrets nahi dikhata.

## 🎯 Summary & Outro

Quick recap question: Deployments ki permission deni hai. `apiGroups` mein kya likhoge? Type in the chat!

> 🎤 **Cue:** Answer: `apps`.

Aaj humne Role, ClusterRole, dono bindings aur `auth can-i` cover kar liya hai.

**Bharosa insaan par karo, access zaroorat par do.**

Ab tak hum API server ke through bol rahe the. Agle video mein dekhte hain ki security ki aur kaunsi deewarein hain. Like, subscribe, milte hain!
