# 🎬 Kubernetes Certificates: TLS, CA aur Client Certs — Manuscript

> **Source:** [32-Certificates-TLS, K8s-CA, Client-Certificates.md](<../32-Certificates-TLS, K8s-CA, Client-Certificates.md>)

## 🎬 Hook

Hey everyone! Welcome to my channel. Browser mein bank ki website kholi, address ke paas chhota sa taala 🔒. Aap befikr password daal dete ho. Par us taale ke peeche hota kya hai?

Aur ek subah aisa hota hai: `kubectl` chalaya, aur aaya "x509: certificate has expired". Poora cluster chal raha hai, par aap andar nahi ja sakte! Aaj is taale ko khol kar dekhte hain.

## 💡 Core Concept (What)

Certificate do cheezein deta hai:

1. **Encryption:** beech mein koi padh nahi sakta.
2. **Pehchaan:** saamne wala sach mein wahi hai.

Aaj ki analogy: **passport**.

- **Private key:** aapki ungli ka nishaan. Kabhi kisi ko nahi.
- **CSR:** passport ka application form.
- **CA, Certificate Authority:** passport office.
- **Certificate:** passport, office ki mohar ke saath.

Airport wala aapko nahi jaanta. Par passport office ki mohar ko jaanta hai. Bas, isi bharose par internet chalta hai.

## 🤔 Why

Kubernetes mein har jagah certificates hain:

- API server aur kubelet ke beech.
- etcd ke members ke beech.
- `kubectl` aur API server ke beech.
- Naya node cluster mein judte waqt, jise TLS bootstrapping kehte hain.

Apne cluster mein dekho:

```bash
ls /etc/kubernetes/pki/
```

## 🧬 Variations: Do tarah ki encryption

**Symmetric:** ek hi chaabi, taala lagane aur kholne ki. Fast! Par chaabi dost tak kaise pahunchaoge? Raaste mein chor ne copy kar li toh?

**Asymmetric:** do chaabiyan.

- **Public key:** khula taala. Sabko baant do.
- **Private key:** uski ek hi chaabi, sirf aapke paas.

Public se band karo, private se khulega: **raaz bhejne** ke liye. Private se sign karo, public se check hoga: **saabit karne** ke liye ki aapne hi bheja.

Rule: jis key se band kiya, usi se nahi khulega. Hamesha doosri.

🗣️ Aapko mujhe secret file bhejni hai. Kiski kaunsi key use karoge? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: meri public key. Kholunga main apni private key se.

## 🏗️ Architecture / Deep Dive

### 1. Dono ka best: Hybrid

> 🖥️ **Screen:** [32-tls-hybrid.gif](../images/32-tls-hybrid.gif)

Asymmetric safe hai par slow. Symmetric fast hai par chaabi bhejna mushkil. Toh? Dono!

1. Client bola hello.
2. Server ne certificate dikhaya aur sign karke saabit kiya ki wo usi ka hai.
3. Client ne CA ki mohar check ki.
4. Dono ne milkar ek **same** symmetric key bana li, bina use bheje.
5. Ab saara data us fast key se.

Yahi HTTPS hai.

### 2. SSH se samjho

Linux mein ye aap pehle kar chuke ho:

```bash
ssh-keygen
```

`~/.ssh/` mein:

- `id_rsa`: private key. Naye systems mein `id_ed25519` bhi hota hai.
- `id_rsa.pub`: public key.
- `authorized_keys`: jin jin ko andar aane dena hai, unki public keys.

Dost ko access dena hai? Apni private key **mat do**. Uski **public key** apni `authorized_keys` mein daalo.

### 3. OpenSSL: Key, CSR

```bash
# Private key
openssl genrsa -out my-bank.key 2048

# Usse public key
openssl rsa -in my-bank.key -pubout > mybank.pem

# Passport ka form, CSR
openssl req -new -key my-bank.key -out my-bank.csr \
  -subj "/C=US/ST=CA/O=MyOrg, Inc./CN=mydomain.com"
```

⚠️ Note mein `1024` likha hai:

```bash
openssl genrsa -out my-bank.key 1024
```

1024 bit aaj **kamzor** maana jaata hai. Hamesha kam se kam 2048.

CSR ke fields: `C` country, `ST` state, `O` organization, `CN` common name, yaani aap kaun ho.

Naam ka convention: `.key` ya `-key.pem` private. `.crt` ya `.pem` certificate. Dikhe `key`, toh chhupao!

### 4. Browser bharosa kaise karta hai?

Browser aur OS mein duniya ke bade CAs ki public keys pehle se bhari hoti hain. CA apni **private key** se certificate sign karta hai. Browser CA ki **public key** se signature check karta hai. Match hua, taala dikha. Nahi hua, laal warning.

Ek aur modern baat: website ka naam ab `CN` se nahi, **SAN**, yaani Subject Alternative Name se check hota hai.

### 5. Kubernetes ka apna passport office

> 🖥️ **Screen:** [32-cluster-ca-trust.png](../images/32-cluster-ca-trust.png)

Cluster ka apna CA hota hai. Sab components ek doosre par isliye bharosa karte hain, kyunki sabke passport par ek hi office ki mohar hai.

Banane ke tools: **OpenSSL** haath se, **CFSSL** automation ke liye, **EASYRSA** aasaan wrapper. kubeadm ye sab khud kar deta hai.

CA banate hain:

```bash
openssl genrsa -out ca.key 2048
openssl req -new -key ca.key -out ca.csr -subj "/CN=KUBERNETES-CA"
openssl x509 -req -in ca.csr -signkey ca.key -out ca.crt
```

Note mein yahan bhi 1024 hai:

```bash
openssl genrsa -out ca.key 1024
```

Aap 2048 hi rakho. Teesri command dekho: `-signkey ca.key`. CA ne apna passport **khud** sign kiya. Kisi upar wale ne nahi. Isliye ise self-signed root kehte hain.

> 🎤 **Cue:** Ye samajhne ke liye hai. `-days` na do toh OpenSSL sirf 30 din deta hai. Asli CA mein `CA:TRUE` extension bhi chahiye, jo kubeadm khud lagata hai.

⚠️ `ca.key` cluster ki sabse kimti file hai. Ye gayi, toh koi bhi admin ka passport chhaap lega!

### 6. Admin user ka certificate

> 🖥️ **Screen:** [32-client-certificate-flow.gif](../images/32-client-certificate-flow.gif)

```bash
openssl genrsa -out admin.key 2048
openssl req -new -key admin.key -out admin.csr -subj "/CN=kube-admin"
openssl x509 -req -in admin.csr -CA ca.crt -CAkey ca.key -out admin.crt
```

Teen steps hamesha: **key, form, mohar.** Purane OpenSSL mein `-CAcreateserial` bhi lagana padta hai.

Ab sabse important baat: Kubernetes ko naam kahan se pata chalta hai?

- `CN` = **username**.
- `O` = **group**.

Yaad hai pichle video mein bola tha ki `User` ka koi object nahi hota? Bas, yahi se aata hai!

⚠️ Is example mein sirf `CN=kube-admin` hai. Login ho jayega, par permission kuch nahi milegi. RBAC binding chahiye, ya group. Cluster admin group `O=system:masters` hai, par wo RBAC ko poora bypass karta hai aur certificate wapas bhi nahi liya ja sakta. Isliye use roz ke kaam mein mat do.

### 7. Kaun, kis naam se?

> 🖥️ **Screen:** CN table dikhao

- Admin: `CN=kube-admin`
- Scheduler: `CN=system:kube-scheduler`
- Controller manager: `CN=system:kube-controller-manager`
- API server: `CN=kube-apiserver`
- kubelet: `CN=system:node:<node-name>`, saath mein `O=system:nodes`
- etcd: `CN=etcd-server` ya `CN=etcd-peer`

Naam galat hua, toh RBAC match nahi karega, chahe certificate asli ho.

### 8. Certificate ke andar jhaanko

```bash
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -text -noout
```

Teen cheezein dhoondo:

- **Subject Alternative Name:** kin naamon aur IPs ke liye valid.
- **Issuer:** kis CA ne sign kiya.
- **Validity:** kab tak.

Sirf expiry:

```bash
openssl x509 -enddate -noout -in /etc/kubernetes/pki/apiserver.crt
```

kubeadm cluster mein sab ek saath:

```bash
sudo kubeadm certs check-expiration
```

### 9. kubectl hi nahi chal raha, ab?

API server down hai toh `kubectl logs` kaise chalega? Neeche utro:

```bash
# etcd service ki tarah chal raha ho
journalctl -u etcd.service -l

# Purana Docker runtime
docker logs <container-id>

# containerd ya CRI-O
crictl ps -a
crictl logs <container-id>
```

Error `x509: certificate signed by unknown authority`? Matlab passport par kisi aur office ki mohar hai. Galat `ca.crt`, ya kubeconfig kisi purane cluster ka.

### 10. Cheat sheet

```bash
openssl genrsa -out <name>.key 2048
openssl req -new -key <name>.key -out <name>.csr -subj "/CN=<common-name>"
openssl x509 -req -in <name>.csr -signkey <name>.key -out <name>.crt
openssl x509 -req -in <name>.csr -CA ca.crt -CAkey ca.key -out <name>.crt
openssl rsa -in <name>.key -pubout > <name>.pem
openssl x509 -in <path-to-cert>.crt -text -noout
journalctl -u <service-name>.service -l
```

`-signkey` sirf CA ke liye. `-CA -CAkey` baaki sabke liye.

### 11. Best practices

- Private key kabhi share nahi.
- Expiry par nazar. kubeadm ke client aur server certs aksar **ek saal** ke hote hain!
- `kubeadm certs renew` ya cert-manager se automate karo.
- `ca.key` ko sabse zyada bachao.
- CN soch kar, RBAC se match.
- Production se pehle `-text -noout` se check.
- Logs ek jagah.

## 💻 Practical / Terminal Touch

Cluster ki zaroorat nahi, laptop par karo:

```bash
mkdir cert-lab && cd cert-lab
openssl genrsa -out ca.key 2048
openssl req -new -key ca.key -out ca.csr -subj "/CN=MERA-CA"
openssl x509 -req -in ca.csr -signkey ca.key -out ca.crt -days 365

openssl genrsa -out student.key 2048
openssl req -new -key student.key -out student.csr -subj "/CN=student/O=devops"
openssl x509 -req -in student.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out student.crt -days 30

openssl verify -CAfile ca.crt student.crt
openssl x509 -in student.crt -noout -subject -issuer -enddate
cd .. && rm -r cert-lab
```

Expected result: `student.crt: OK`. Subject mein `student`, issuer mein `MERA-CA`. Mubarak ho, aapne apna passport office khol liya!

## 🎯 Summary & Outro

Quick recap question: Kubernetes client certificate mein username kis field se aata hai? Type in the chat!

> 🎤 **Cue:** Answer: CN. Group O se.

Aaj humne encryption, CA, CSR, client certificates aur debugging cover kar liya hai.

**Internet bharose par nahi, bharose ke saboot par chalta hai.**

Agle video se networking ki neev: Linux networking. Like, subscribe, milte hain!
