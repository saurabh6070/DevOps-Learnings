# 🎬 Amazon EKS Setup: Kubernetes, Bina Control Plane ki Tension — Manuscript

> **Source:** [06-Setting-Up-EKS.md](../06-Setting-Up-EKS.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Pichle video mein humne kubeadm se cluster banaya. Kernel modules, containerd, certificates, token. Pasina aa gaya tha na?

Ab socho aap ek startup ho. Aapko app banani hai, control plane ki raat bhar chowkidaari nahi karni. Aaj AWS se bolenge, "Bhai, dimaag tu sambhaal, muscle main dekhta hoon." Iska naam hai **EKS**.

⚠️ Shuru mein hi bol raha hoon: aaj ka lab **free nahi hai**. EKS control plane, EC2 nodes aur load balancer, sabka har ghante paisa lagta hai. Current rate AWS pricing page par dekh lena. Aur end mein cleanup karna hi karna hai!

## 💡 Core Concept (What)

**Elastic Kubernetes Service**, yaani AWS ka managed Kubernetes.

Analogy: **serviced apartment**. Building, lift, security, bijli, sab owner dekhta hai. Aap sirf apna flat sajate ho.

- Building ka owner **AWS** hai: API server, etcd, scheduler, controllers.
- Flat **aapka** hai: worker nodes, yaani EC2, aur aapki apps.

> 🖥️ **Screen:** [06-eks-architecture.png](../images/06-eks-architecture.png)

Isliye `kube-system` mein aapko API server ya etcd ke Pods **nahi** dikhenge. Wo AWS ke paas hain.

## 🤔 Why EKS?

- Control plane AWS chalata hai, multiple Availability Zones mein. Matlab highly available.
- Security aur patching ka kaam kam.
- IAM, VPC, CloudWatch aur WAF ke saath integration.

Ek galatfehmi door karo. Note kehta hai ki EBS ya Nginx jaise controllers install nahi karne padte. Aisa nahi hai. AWS core control plane chalata hai, par EBS CSI driver, ingress controller aur load balancer controller aapko add karne padte hain. Kuch EKS add-ons ke roop mein aasaani se mil jaate hain.

## 🏗️ Architecture / Deep Dive

### 1. Taiyaari

- AWS account, IAM permissions ke saath
- Ek Ubuntu EC2, jahan se commands chalengi. Aapka laptop bhi chalega.
- Us EC2 ke liye IAM role. Note mein iska naam `AWS_ADMIN_ROLE` hai. Practice mein admin chalega, office mein sirf zaroori permissions do.
- Teen tools: AWS CLI, eksctl, kubectl

### 2. AWS CLI: Pehchaan karwao

```bash
aws --version
aws configure
```

Pehla check karta hai ki install hai. Doosra access key, secret, region aur output format poochta hai. Agar EC2 par IAM role laga hai, toh keys daalne ki zaroorat nahi, sirf region set karo. Ye zyada safe hai.

⚠️ Access keys kabhi screen par, Git mein ya chat mein mat dikhana.

Confirm karo ki aap kaun ho:

```bash
aws sts get-caller-identity
```

### 3. eksctl: EKS ka remote control

```bash
curl --silent --location "https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_$(uname -s)_amd64.tar.gz" | tar xz -C /tmp
sudo mv /tmp/eksctl /usr/local/bin
sudo chmod +x /usr/local/bin/eksctl
eksctl version
```

> 🎤 **Cue:** Note wala link purana hai: `weaveworks` organisation, `amd.tar.gz`, aur chmod mein `/usr/bin`. Screen par upar wala version dikhao.

Download, extract, sahi folder mein rakho, version check. Bas.

### 4. kubectl

```bash
curl -O https://s3.us-west-2.amazonaws.com/amazon-eks/1.31.2/2024-11-15/bin/linux/amd64/kubectl
chmod +x ./kubectl
mkdir -p $HOME/bin && cp ./kubectl $HOME/bin/kubectl && export PATH=$HOME/bin:$PATH
kubectl version --client
source <(kubectl completion bash)
```

Yahan version 1.31.2 likha hai. Aapka cluster jis version ka hai, kubectl usse zyada se zyada ek minor version aage ya peeche hona chahiye. Naya link AWS docs mein milega.

`export PATH` sirf is terminal ke liye hai. Permanent chahiye toh `~/.bashrc` mein daalo. Aakhri line Tab dabane par command poori karti hai. Aur `--short` flag ab hat chuka hai, isliye nahi lagaya.

### 5. Cluster banao: Ek command!

```bash
eksctl create cluster \
  --name my-cluster \
  --region us-west-2 \
  --nodegroup-name my-nodegroup \
  --node-type t2.medium \
  --nodes 3 \
  --nodes-min 1 \
  --nodes-max 4 \
  --with-oidc \
  --managed
```

Flags samjho:

- `--name` aur `--region`: cluster ka naam aur jagah. Mumbai ke liye `ap-south-1`.
- `--nodegroup-name`: EC2 machines ke group ka naam.
- `--node-type`: machine ka size.
- `--nodes 3`: abhi teen chahiye.
- `--nodes-min` aur `--nodes-max`: scaling ki limit. Dhyan rahe, ye sirf limit hai. Apne aap scale karne ke liye Cluster Autoscaler ya Karpenter chahiye.
- `--with-oidc`: Pods ko IAM permissions dene ki taiyaari.
- `--managed`: node group ka lifecycle AWS sambhaalega.

> 🖥️ **Screen:** [06-eksctl-create-flow.gif](../images/06-eksctl-create-flow.gif)

Peeche eksctl **CloudFormation** stacks banata hai. Pehla stack network, IAM roles aur control plane. Doosra node group. Phir nodes join hote hain, aur kubeconfig apne aap ban jaata hai. 15 se 20 minute lag sakte hain, toh video pause karke aa jao.

```bash
kubectl get nodes
```

Teen nodes, sab `Ready`. Mubarak ho!

🗣️ Is cluster mein `kubectl get pods -n kube-system` karoge, toh etcd dikhega ya nahi? Chat mein answer likho!

> 🎤 **Cue:** Answer: nahi, wo AWS manage karta hai.

### 6. App deploy karo

```bash
kubectl create deployment nginx --image=nginx --replicas=3
kubectl label deployment nginx env=prod
```

Dhyan do! Note mein yahan `kubectl create deployment` ke saath `--labels` flag hai. Is command mein wo flag hota hi nahi, error aayega. Deployment ke Pods ko `app=nginx` label khud mil jaata hai. `env=prod` yahan humne sirf Deployment par lagaya hai.

Ab duniya ke liye kholo:

```bash
kubectl expose deployment nginx \
  --name=nginx-lb \
  --type=LoadBalancer \
  --port=80 \
  --target-port=80 \
  --labels="app=nginx,env=prod"
```

`--port` load balancer ka port. `--target-port` container ka port. `--type=LoadBalancer` hi asli jaadu hai.

```bash
kubectl get pods -l app=nginx
kubectl get svc nginx-lb
```

`EXTERNAL-IP` mein ek lamba DNS naam aayega. Do-teen minute ruko, phir browser mein `http://` ke saath kholo. Pehle `<pending>` dikhega, tension mat lo.

### 7. LoadBalancer ke peeche kya hua?

Aapne Service banayi, AWS ne ek asli **ELB** bana diya. Security group mein port 80 allow hona chahiye. Aur WAF, yaani web firewall, bhi lagta hai. Bas ek baat: WAF **Application Load Balancer** par lagta hai, jo aap Ingress ke saath banate ho. Service wale network ya classic load balancer par nahi.

### 8. Ingress: Ek gate, sab flats

Das microservices, das load balancers? Matlab das bill! Uski jagah **Ingress** use karo. Ek load balancer, aur andar rules: `/cart` idhar, `/payment` udhar.

Rules lagu karne ka kaam **Ingress controller** karta hai. Aur note se alag baat suno: AWS ise khud install **nahi** karta. Aapko **AWS Load Balancer Controller** install karna padta hai. EKS Auto Mode mein load balancing built-in aata hai. Ingress ka poora episode aage aayega.

## 💻 Practical / Terminal Touch

Aaj ka sabse zaroori practical: **cleanup!** ⚠️

```bash
# 1. Pehle Service, taaki load balancer hat jaye
kubectl delete svc nginx-lb
kubectl delete deployment nginx

# 2. Phir poora cluster
eksctl delete cluster --name my-cluster --region us-west-2

# 3. Pakka karo
eksctl get cluster --region us-west-2
```

⚠️ `delete cluster` se wapsi nahi hai, naam do baar padho.

Expected result: aakhri command mein `my-cluster` nahi dikhega. AWS console mein EC2, Load Balancers aur CloudFormation bhi ek baar dekh lena. Service pehle isliye delete ki, kyunki load balancer reh gaya toh VPC delete hone mein atak sakta hai.

## 🎯 Summary & Outro

Quick recap question: EKS mein AWS kya sambhaalta hai aur aap kya? Comment mein likho.

Aaj humne EKS, eksctl, cluster creation, LoadBalancer aur Ingress ka idea cover kar liya hai.

**Managed service ka matlab zimmedari khatam nahi, zimmedari baant li.**

Agle video mein Kubernetes objects ko pro ki tarah manage karna seekhenge. Subscribe karo, aur cleanup screenshot comment mein daalo!
