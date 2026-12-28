# 🎬 Secrets Management: Kaunsa Tareeka Kab? — Manuscript

> **Source:** [17-ConfigMaps, Secrets, Vault-Detailed-Explanation.md](<../17-ConfigMaps, Secrets, Vault-Detailed-Explanation.md>)
> **Pehle dekho:** [16, Part 1](<16-ConfigMaps, Secrets, SecretManager, Vault-Part-1.md>) aur [16, Part 2](<16-ConfigMaps, Secrets, SecretManager, Vault-Part-2.md>)

> 🎤 **Cue:** Is note ke YAML aur commands 16 wale hi hain, aur un dono episodes mein poore cover ho chuke hain. Yahan hum "kyun" aur "kab" par time dete hain. Demo dobara chahiye toh 16 ka link do.

## 🎬 Hook

Hey everyone! Welcome to my channel. Kisi ko car chalani aati hai, par ye nahi pata ki highway par kaunsa gear lagana hai. Gaadi chalegi, par engine royega.

Pichle do videos mein aapne ConfigMap, Secret, ESO aur Vault ki commands seekh li. Aaj gear lagana seekhenge. Interview mein bhi yahi poocha jaata hai: "Aapne ye kyun chuna?"

## 💡 Core Concept (What)

Ek line yaad rakho:

- **ConfigMap:** meri app ko **kya karna** hai.
- **Secret:** meri app **kaun hai**, ye saabit kaise karegi.

Aaj ki analogy: **naye employee ka pehla din**. HR ka handbook ConfigMap hai: office timing, dress code. ID card aur laptop ka password Secret hai. Handbook kho gayi, koi baat nahi. ID card kho gaya, toh security ko phone!

## 🤔 Why

Ise **twelve-factor app** ka idea kehte hain: config ko code se alag rakho. Fayda? Jo image dev mein test hui, **wahi** image staging aur production mein jaati hai. Har environment ke liye naya build nahi, toh "mere yahan toh chal raha tha" bhi kam.

Config badla toh file badli, image nahi.

## 🧬 Variations: Banane ke teen tareeke, kab kaunsa?

- **`--from-literal`:** jaldi mein test karna hai.
- **`--from-file`:** file pehle se hai, jaise `nginx.conf` ya `application.properties`.
- **YAML manifest:** real project. Git mein version, code review, aur baar baar apply.

Secret ke YAML mein do raaste: `data` mein khud Base64 karo, `stringData` mein seedha likho. Dono hi cases mein asli password wali file Git mein nahi jaati!

## 🏗️ Architecture / Deep Dive

### 1. Env variable ya volume mount?

> 🖥️ **Screen:** [16-config-into-pod.png](../images/16-config-into-pod.png)

**Env variable tab, jab** chhoti value hai aur app `process.env` ya `os.environ` se padhti hai. Yaad rahe, ye container start hone par ek hi baar set hota hai. ConfigMap ho ya Secret, dono mein yahi rule.

**Volume tab, jab** poori file chahiye, ya bina restart update chahiye. Kubernetes pata hi nahi chalne deta, app ko normal file dikhti hai.

**`envFrom` tab, jab** saari keys chahiye. Par keys ke naam `APP_ENV` jaise hone chahiye. `sample.conf` jaisa naam environment variable ke liye achha nahi, shell mein use hi nahi hoga. Versions ke hisaab se ye skip bhi ho sakta hai.

**Production mein** dono saath: chhoti values env mein, poori file mount mein. Aur do replicas hain toh dono Pods **ek hi** ConfigMap padhte hain, config hamesha same.

🗣️ Secret update kiya, Pod env variable use kar raha hai. Naya password mila? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: nahi. `kubectl rollout restart` chahiye.

### 2. Base64 ke baare mein ek aakhri baar

Encoding aur encryption mein ek hi fark hai: **chaabi**. Base64 mein koi chaabi nahi hoti, toh koi bhi khol lega. kubectl se, API se, ya etcd ke backup se.

Toh Secret aur ConfigMap mein fark kya hai? Mechanics lagbhag same: dono 1 MB, dono env ya volume. Fark **iraade** ka hai. Secret kehne se RBAC alag laga sakte ho, encryption at rest on kar sakte ho, aur team samajh jaati hai ki ye cheez naazuk hai.

Aur isiliye galti aasaan hai! Password ConfigMap mein daalo, sab kuch chalega, koi error nahi. Bas chupchaap khatra. Isliye code review mein pakdo.

### 3. "RBAC laga diya, ab safe hain." Sach?

Nahi! Socho: aapne `get secret` sabke liye band kar diya. Par jis developer ko Pod mein `exec` karne ki permission hai, wo andar jaakar `env` chalayega. Password saamne!

Isliye `pods/exec` aur Pod create karne ki permission bhi soch kar do. Aur mount karte waqt `readOnly: true`, taaki ghusa hua process usi raaste se kuch badal na sake.

Doosri badi kami: audit. Kisi ne secret padha, ye default mein record nahi hota. Leak hua toh kaun, kab, kuch pata nahi.

### 4. ImagePullSecret alag kyun hai?

Baaki Secrets **aapki app** ke liye hain. Ye **kubelet** ke liye hai. Container start hone se *pehle* image laani hai, isliye ye container ke andar nahi, **Pod spec** ke level par likha jaata hai: `imagePullSecrets`. Interview mein placement hi poochte hain.

### 5. ESO ka design itna pasand kyun kiya jaata hai?

> 🖥️ **Screen:** [16-eso-sync-flow.gif](../images/16-eso-sync-flow.gif)

Git mein sirf **pata** hai, khazana nahi. Asli value locker se nikal kar seedha cluster ke Secret mein jaati hai.

Locker cluster ke **bahar** hai, toh etcd leak hone par bhi poora locker nahi gaya. Sirf wahi secrets jo cluster mein sync hue.

Aur AWS ke do login tareeke yaad hain?

- **IRSA, IAM role:** koi permanent key nahi. Production.
- **Access keys:** jaldi demo ke liye. Par socho, jis cheez se bachne ke liye ye sab banaya, wahi static key wapas cluster mein aa gayi!

### 6. Vault ka asli hathiyaar: TTL

> 🖥️ **Screen:** [16-vault-kubernetes-auth.gif](../images/16-vault-kubernetes-auth.gif)

Normal password leak hua, toh jab tak aap na badlo, chalta rahega. Mahino tak! Vault ka dynamic credential leak hua, toh ek ghante mein khud mar jayega. Ise kehte hain **blast radius chhota karna**.

Access control do hisson mein hai:

- **Policy:** kaunsa **raasta** padh sakte ho.
- **Role:** **kaunsa** ServiceAccount, **kis** namespace se, **kitni der** ke liye.

Aur sabse common problem: SecretStore `Valid` nahi ho raha. 90 percent soch yahin lagao: role ka naam galat, ya ServiceAccount ka naam ya namespace match nahi. `kubectl describe secretstore` se shuru karo.

Doosra trap: policy mein path `secret/data/...` likhna hai, par `remoteRef.key` mein `data` **nahi**, ESO khud jodta hai.

### 7. Vault kahan chalayein?

- **Cluster ke andar, Helm se:** sab ek jagah, aasaan.
- **Bahar, EC2 par:** cluster gira toh bhi Vault khada hai. Agar Vault hi cluster ka access sambhaalta hai, toh ye samajhdaari hai.

### 8. Decision table

> 🖥️ **Screen:** ye table badi karke dikhao

| Aapki situation | Kya chuno |
|---|---|
| Log level, feature flag, URL | ConfigMap |
| Local practice, demo | Kubernetes Secret |
| AWS par ho, simple aur managed chahiye | AWS Secrets Manager + ESO |
| Kai clouds, on-premise, ya dynamic credentials | Vault + ESO |
| GitOps (ArgoCD, Flux) | ESO, chahe locker koi bhi ho |

Vault taaqatwar hai, par use chalane ke liye team chahiye. Teen log ka startup hai, toh pehle managed locker lo.

### 9. Das layers, teen group

Defence in depth ki das layers 16 mein ek ek dekhi thi. Yaad rakhne ka tareeka:

- **Git se pehle, layer 1 aur 2:** ignore files aur GitLeaks.
- **Cluster ke andar, layer 3 se 5:** Secret object, RBAC, encryption at rest.
- **Bahar ka lifecycle, layer 6 se 10:** Secrets Manager, Vault, ESO, rotation, audit.

Ek layer akeli kaafi nahi hoti.

## 💻 Practical / Terminal Touch

RBAC wala chor-darwaza khud dekho:

```bash
kubectl create secret generic raaz --from-literal=PASSWORD=chai123
kubectl run jasoos --image=busybox:1.36 --restart=Never --overrides='{"spec":{"containers":[{"name":"jasoos","image":"busybox:1.36","command":["sleep","600"],"envFrom":[{"secretRef":{"name":"raaz"}}]}]}}'
kubectl wait --for=condition=Ready pod/jasoos --timeout=60s

# "get secret" nahi chalaya, phir bhi:
kubectl exec jasoos -- printenv PASSWORD

# Safai
kubectl delete pod jasoos
kubectl delete secret raaz
```

Expected result: `chai123`. Ab check karo ki aapke cluster mein kis kis ko `exec` allowed hai:

```bash
kubectl auth can-i create pods/exec
```

## 🎯 Summary & Outro

Teen interview questions, jaldi jaldi:

1. ConfigMap aur Secret mein asli fark? **Iraada aur access control, mechanics nahi.**
2. ESO kya solve karta hai? **Git mein reference, value nahi.**
3. Vault, Secrets Manager se aage kahan? **Dynamic, short-lived credentials, aur cloud-agnostic.**

> 🎤 **Cue:** Har sawaal ke baad 5 second ruko, phir answer bolo.

Aaj humne decision making, RBAC ka chor-darwaza, TTL aur das layers cover kar liya hai.

**Tool jaanna skill hai. Kab nahi use karna, ye jaanna experience hai.**

Agle video mein storage ki duniya shuru: Docker storage aur CSI. Like, subscribe, milte hain!
