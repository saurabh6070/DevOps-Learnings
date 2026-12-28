# 🎬 ConfigMaps aur Secrets, Part 1: Config ko Code se Alag Karo — Manuscript

> **Source:** [16-ConfigMaps, Secrets, SecretManager, Vault.md](<../16-ConfigMaps, Secrets, SecretManager, Vault.md>), sections 1 to 4
> **Next episode:** [Part 2](<16-ConfigMaps, Secrets, SecretManager, Vault-Part-2.md>): AWS Secrets Manager, External Secrets Operator aur Vault

## 🎬 Hook

Hey everyone! Welcome to my channel. Paytm ki app socho. Test wala version test database se judta hai, asli wala asli database se. Kya dono ke liye alag app banayi? Nahi! App ek hi hai, sirf **settings** alag hain.

Ab dusri kahani. Ek developer ne password code mein likh diya aur GitHub par daal diya. Kuch hi minute mein bots ne dhoond liya. Aise cases sach mein hote hain!

Aaj dono seekhenge: settings kahan rakhein, aur password kahan rakhein.

## 💡 Core Concept (What)

Aaj ki analogy: **ek hotel**.

- **ConfigMap** reception ka notice board hai. Breakfast ka time, WiFi ka naam. Sab padh sakte hain.
- **Secret** reception ke peeche ki chaabi wali drawer hai. Sabke liye nahi.

ConfigMap mein non-sensitive config, key-value form mein. Secret mein passwords, tokens, SSH keys, TLS certificates.

> 🖥️ **Screen:** [16-config-into-pod.png](../images/16-config-into-pod.png)

Dono Pod mein do tareekon se jaate hain: **environment variable** ban kar, ya **file** ban kar.

## 🤔 Why

- Ek image, teen environments: dev, staging, prod.
- Log level badalna hai? Image dobara build mat karo.
- Passwords code aur Git se bahar.

ConfigMap mein kya jaata hai? `.conf`, `.yaml`, `.properties` files, database host, feature flags, log level, aur container ke arguments.

⚠️ Password ConfigMap mein **kabhi nahi**!

## 🏗️ Architecture / Deep Dive

### 1. ConfigMap banane ke teen tareeke

**Pehla, seedha command se:**

```bash
kubectl create configmap mymap --from-literal=sample.conf="This is my configuration file."
kubectl get configmap mymap
kubectl describe configmap mymap
```

**Doosra, file se:**

```bash
echo "This is my configuration file." > sample.conf
kubectl create configmap mymap --from-file=sample.conf
kubectl get configmap mymap -o yaml
```

File ka naam key ban jaata hai, aur andar ka content value. `mymap` pehle se hai toh "already exists" aayega; pehle `kubectl delete configmap mymap` karo.

**Teesra, YAML se.** Production ka tareeka:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: mymap
  namespace: default
data:
  APP_ENV: "production"
  LOG_LEVEL: "info"
  DB_HOST: "postgres.default.svc.cluster.local"
  sample.conf: |
    This is my configuration file.
    db_host=localhost
    db_port=5432
    log_level=info
```

Yahan `spec` nahi, `data` hai. Upar ki teen simple keys. Neeche ek poori file, aur `|` ka matlab hai multi-line text.

```bash
kubectl apply -f configmap-mymap.yaml
```

### 2. Use case 1: File bana kar mount karo

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: myvolconfig2
spec:
  containers:
  - name: c1
    image: ubuntu
    command: ["/bin/bash", "-c", "while true; do echo Hello; sleep 5; done"]
    volumeMounts:
    - name: testconfigmap
      mountPath: "/tmp/config"
  volumes:
  - name: testconfigmap
    configMap:
      name: mymap
      items:
      - key: sample.conf
        path: sample.conf
```

Neeche se upar padho. Volume ConfigMap se aa raha hai. `items` bolta hai kaunsi key kis naam ki file banegi. Aur `mountPath` batata hai kahan dikhegi. Volume aur mount ka `name` same hona chahiye.

```bash
kubectl apply -f pod-configmap-volume.yaml
kubectl exec -it myvolconfig2 -- cat /tmp/config/sample.conf
```

Container ke andar ek normal file mil gayi!

Aur bonus: ConfigMap badla, toh file bhi thodi der mein **khud** update ho jaati hai. Aksar ek-do minute ke andar. Do cautions: app ko file dobara padhni aani chahiye, aur `subPath` se mount kiya toh update nahi aata.

### 3. Use case 2: Ek key, ek environment variable

```yaml
    env:
    - name: MYENV
      valueFrom:
        configMapKeyRef:
          name: mymap
          key: sample.conf
```

```bash
kubectl apply -f pod-configmap-env.yaml
kubectl exec -it myvolconfig -- env | grep MYENV
```

⚠️ Bada fark! Environment variable apne aap update **nahi** hota. Container start hote waqt jo value thi, wahi rahegi. Naya value chahiye toh Pod restart karo. Deployment ho toh:

```bash
kubectl rollout restart deployment/webapp
```

🗣️ Config badla, restart nahi karna. File mount ya env variable? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: file mount.

### 4. Use case 3: Saari keys ek saath

```yaml
    envFrom:
    - configMapRef:
        name: mymap
```

`env` ki jagah `envFrom`, `configMapKeyRef` ki jagah `configMapRef`. Poora ConfigMap environment mein.

```bash
kubectl apply -f pod-configmap-envfrom.yaml
kubectl exec -it myvolconfig-envfrom -- env | grep -E "APP_ENV|LOG_LEVEL|DB_HOST"
```

### 5. Use case 4: Asli Deployment mein

Real project mein dono tareeke saath chalte hain. `app-config` ConfigMap mein `APP_ENV`, `LOG_LEVEL`, `MAX_CONNECTIONS`, aur ek poori `app.properties` file hai.

> 🖥️ **Screen:** Deployment ka ye hissa dikhao

```yaml
        env:
        - name: APP_ENV
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: APP_ENV
        - name: LOG_LEVEL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: LOG_LEVEL
        volumeMounts:
        - name: app-properties
          mountPath: /app/config
          readOnly: true
      volumes:
      - name: app-properties
        configMap:
          name: app-config
          items:
          - key: app.properties
            path: app.properties
```

Chhoti settings env mein, poori file mount mein. Simple rule.

```bash
kubectl apply -f configmap-app-config.yaml
kubectl apply -f deployment-with-configmap.yaml
kubectl exec -it <webapp-pod> -- cat /app/config/app.properties
kubectl exec -it <webapp-pod> -- env | grep APP_ENV
```

### 6. Secret: Drawer, par lock kahan hai?

Ab sach suno, thoda shocking hai. Secret default mein **encrypted nahi** hota. Sirf **Base64** encoded hota hai.

```bash
echo -n "mypassword123" | base64
# bXlwYXNzd29yZDEyMw==

echo -n "bXlwYXNzd29yZDEyMw==" | base64 -d
# mypassword123
```

Koi chaabi lagi? Nahi! Base64 taala nahi hai, bas doosri lipi mein likhna hai. Isliye production mein encryption at rest aur RBAC zaroori hai.

Aur `-n` mat bhoolna. Uske bina ek nayi line bhi encode ho jaati hai, aur login fail hota hai. Ghanton ki debugging bacha raha hoon!

### 7. Secret banane ke teen tareeke

**File se:**

```bash
echo -n "root" > username.txt
echo -n "mypassword123" > password.txt

kubectl create secret generic mysecret \
  --from-file=username.txt \
  --from-file=password.txt

kubectl get secret mysecret -o yaml
```

**Literal se:**

```bash
kubectl create secret generic mysecret \
  --from-literal=username=root \
  --from-literal=password=mypassword123
```

⚠️ Is tareeke mein password aapki shell history mein bhi chala jaata hai.

**YAML se:**

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: mysecret
  namespace: default
type: Opaque
data:
  username.txt: cm9vdA==
  password.txt: bXlwYXNzd29yZDEyMw==
```

`Opaque` matlab general type. `data` mein Base64 values. Haath se encode nahi karna? `stringData` use karo, Kubernetes khud karega.

```bash
kubectl apply -f secret-mysecret.yaml
kubectl get secret mysecret -o jsonpath='{.data.username\.txt}' | base64 -d
```

Key mein dot hai, isliye `\.` likha.

### 8. Secret ko file ki tarah mount karo

```yaml
    volumeMounts:
    - name: testsecret
      mountPath: "/tmp/mysecret"
      readOnly: true
  volumes:
  - name: testsecret
    secret:
      secretName: mysecret
```

Dhyan do: ConfigMap mein `name` tha, yahan `secretName` hai. Interview wala chhota sawaal!

```bash
kubectl apply -f pod-secret-volume.yaml
kubectl exec -it myvolsecret -- ls /tmp/mysecret/
kubectl exec -it myvolsecret -- cat /tmp/mysecret/username.txt
kubectl exec -it myvolsecret -- cat /tmp/mysecret/password.txt
```

Har key ek file ban gayi, aur Kubernetes ne decode karke diya. Container ko plain text milta hai.

> 🎤 **Cue:** Note ke Secret examples `centos` image use karte hain, jo ab maintain nahi hoti. Demo `ubuntu` se karo.

### 9. Secret ko env variable ki tarah

```yaml
    env:
    - name: DB_USERNAME
      valueFrom:
        secretKeyRef:
          name: mysecret
          key: username.txt
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: mysecret
          key: password.txt
```

```bash
kubectl apply -f pod-secret-env.yaml
kubectl exec -it mysecret-env-pod -- env | grep DB_
```

`configMapKeyRef` ki jagah `secretKeyRef`. Baaki sab same. Passwords ke liye file mount thoda behtar hai, kyunki env variables crash logs mein leak ho sakte hain.

### 10. Real Deployment, DB credentials ke saath

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: db-credentials
type: Opaque
stringData:
  DB_HOST: "postgres.default.svc.cluster.local"
  DB_PORT: "5432"
  DB_NAME: "payments"
  DB_USER: "payments_user"
  DB_PASSWORD: "SuperSecret123!"
```

Aur Deployment mein bas itna:

```yaml
        envFrom:
        - secretRef:
            name: db-credentials
```

```bash
kubectl apply -f secret-db-creds.yaml
kubectl apply -f deployment-with-secret.yaml
kubectl exec -it <payments-pod> -- env | grep DB_
```

Saari keys andar. Sirf ek chahiye toh wahi `secretKeyRef`.

### 11. ImagePullSecret: Private godown ki chaabi

> 🖥️ **Screen:** [16-imagepullsecret-flow.gif](../images/16-imagepullsecret-flow.gif)

Image private registry mein hai? kubelet ko login chahiye.

```bash
kubectl create secret docker-registry regcred \
  --docker-server=https://index.docker.io/v1/ \
  --docker-username=myuser \
  --docker-password=mypassword \
  --docker-email=myemail@example.com
```

```yaml
spec:
  imagePullSecrets:
  - name: regcred
  containers:
  - name: app
    image: myprivaterepo/myapp:1.0.0
```

```bash
kubectl apply -f pod-with-imagepullsecret.yaml
kubectl describe pod private-image-pod | grep -A5 "Events"
```

Secret usi namespace mein hona chahiye jahan Pod hai. Galat hua toh `ImagePullBackOff`. Aur AWS ECR ka token kuch ghanton mein expire hota hai, toh EKS par node ka IAM role behtar hai.

### 12. ConfigMap vs Secret

> 🖥️ **Screen:** comparison table

- **Kaam:** config vs sensitive data.
- **etcd mein:** ek plain text, doosra Base64. Default mein encrypted dono nahi.
- **Volume aur env:** dono mein chalta hai.
- **Auto update:** dono mein, sirf volume mount par.
- **Size:** dono 1 MB, exact bolein toh 1 MiB.
- **Git mein:** ConfigMap aksar theek. Secret kabhi nahi!

### 13. Native Secrets ki aath kamzoriyan

- Base64 hai, encryption nahi.
- etcd backup leak, toh saare secrets leak.
- Namespace mein zyada access wala sab padh sakta hai.
- `get secret` roko, phir bhi jo Pod bana sakta hai wo Secret mount karke padh lega.
- Password apne aap badalta nahi.
- Kisne padha, default mein pata nahi chalta. API audit logging alag se on karni padti hai.
- Git mein daal nahi sakte.
- Purani value ki history nahi.

Aur yahi hai **GitOps problem**: sab kuch Git mein chahiye, par Secret Git mein daal nahi sakte. Ab? Jawab Part 2 mein!

## 💻 Practical / Terminal Touch

```bash
kubectl create configmap demo --from-literal=LOG_LEVEL=debug
kubectl create secret generic demo-secret --from-literal=password=chai123

kubectl get configmap demo -o yaml
kubectl get secret demo-secret -o jsonpath='{.data.password}' | base64 -d

kubectl delete configmap demo
kubectl delete secret demo-secret
```

Expected result: ConfigMap seedha padha jayega. Secret ek chhoti command mein khul jayega, `chai123`. Ab samjhe, Base64 suraksha kyun nahi hai?

## 🎯 Summary & Outro

Quick recap question: Secret encrypted hota hai ya encoded? Type in the chat!

> 🎤 **Cue:** Answer: default mein sirf Base64 encoded.

Aaj humne ConfigMap, Secret, volume mount, env variables, ImagePullSecret aur Secrets ki limitations cover kar liya hai.

**Encoding chhupata nahi, sirf bhes badalta hai. Asli taala agle video mein lagega.**

Part 2: AWS Secrets Manager, External Secrets Operator aur HashiCorp Vault. Subscribe karo, milte hain!
