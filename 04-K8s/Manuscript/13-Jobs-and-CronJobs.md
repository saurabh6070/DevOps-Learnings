# 🎬 Jobs aur CronJobs: Kaam Karo aur Ghar Jao — Manuscript

> **Source:** [13-Jobs-and-CronJobs.md](../13-Jobs-and-CronJobs.md)

## 🎬 Hook

Hey everyone! Welcome to my channel. Har mahine ki pehli tareekh ko aapke bank ka statement email mein aa jaata hai. Raat ko 2 baje, jab aap so rahe hote ho, koi system utha, lakhon statements banaye, bheje, aur phir so gaya.

Wo web server nahi hai jo 24 ghante chale. Wo ek **kaam** hai. Aata hai, karta hai, chala jaata hai. Kubernetes mein ise kehte hain **Job**. Aur roz khud aane wale ko **CronJob**.

## 💡 Core Concept (What)

Aaj ki analogy: **shaadi ka ghar**.

- **Deployment** ghar ka permanent staff hai. Hamesha chahiye.
- **Job** caterer hai. Aaya, khaana banaya, gaya.
- **CronJob** doodhwala hai. Roz subah same time par.

Job ka vaada: "Jab tak itne Pods **successfully** kaam poora na karein, main haar nahi maanunga."

## 🤔 Why

Deployment ko batch kaam de do, toh kya hoga? Script poori hui, Pod band hua, Deployment bola "Arre mar gaya!" aur phir se chala diya. Script anant kaal tak chalti rahegi!

Job ke asli use cases:

- Batch data processing
- Database migration
- Report banana
- Ek baar ka email ya notification
- Backup
- Video rendering ya file processing

## 🧬 Variations / Types

- **Single Job:** ek Pod, ek kaam.
- **Sequential Job:** paanch kaam, ek ke baad ek.
- **Parallel Job:** paanch kaam, do ek saath.
- **CronJob:** schedule par Job.

## 🏗️ Architecture / Deep Dive

### 1. Job kaise chalta hai

> 🖥️ **Screen:** [13-job-flow.gif](../images/13-job-flow.gif)

Job ne Pod banaya. Pod fail hua. Job ne thoda ruk kar naya Pod banaya. Wo pass hua, exit code 0. Job complete. Ab koi naya Pod nahi.

Ek pakka rule: Job mein `restartPolicy` sirf `Never` ya `OnFailure` hoti hai. ⚠️ `Always` likhoge toh API server reject kar dega. Caterer ko "kabhi mat jaana" bolna hi galat hai!

### 2. Pehla Job

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: math-job
spec:
  template:
    spec:
      containers:
      - name: math
        image: ubuntu
        command: ["expr", "3", "+", "2"]
      restartPolicy: Never
  backoffLimit: 4
```

`apiVersion` dhyan se: `batch/v1`. Container bas 3 plus 2 karega. `backoffLimit: 4` matlab 4 retries tak, uske baad Failed.

```bash
kubectl apply -f math-job.yaml
kubectl get jobs
kubectl get pods
kubectl logs <pod-name>
```

Pod ka status `Completed` dikhega, aur logs mein `5`. `Completed` error nahi hai, ye toh shabaashi hai!

### 3. Important fields

> 🖥️ **Screen:** fields ki list dikhao

- `completions`: kitne Pods ko successfully khatam hona hai.
- `parallelism`: ek saath kitne chalenge.
- `backoffLimit`: kitni retries. Default 6.
- `activeDeadlineSeconds`: poore Job ki maximum umar. Time khatam, Job khatam.
- `ttlSecondsAfterFinished`: khatam hone ke itne second baad Job khud delete.
- `restartPolicy`: `Never` ya `OnFailure`.

TTL ko chhota mat samajhna. Bina iske purane Jobs cluster mein jama hote rehte hain.

### 4. Sequential aur Parallel

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: parallel-job
spec:
  completions: 5
  parallelism: 2
  template:
    spec:
      containers:
      - name: worker
        image: ubuntu
        command: ["echo", "processing item"]
      restartPolicy: Never
```

Paanch orders, do caterers. Do chalenge, jaise hi ek khatam, agla aayega. `parallelism: 2` hata do toh default 1 hai, matlab ek ke baad ek. Wahi sequential Job hai.

Dhyan rakhna: ye paanchon Pods **same** command chalate hain. Har Pod ko alag kaam dena ho toh Indexed Job ya queue use hoti hai.

🗣️ `completions: 6` aur `parallelism: 3`. Agar har Pod 1 minute leta hai, toh lagbhag kitna time? Chat mein answer likho!

> 🎤 **Cue:** 10 second ruko. Answer: lagbhag 2 minute.

### 5. Fail hua toh?

- `restartPolicy: OnFailure`: **same Pod** mein container restart.
- `restartPolicy: Never`: **naya Pod** banta hai. Purana fail wala rehta hai, toh logs dekh sakte ho.

Debug karna ho toh `Never` behtar hai. Retry tab tak, jab tak completions poore na hon ya `backoffLimit` na aa jaye.

```bash
kubectl describe job <job-name>
```

Isme events, retries aur backoff ki kahani milegi.

### 6. Job ki commands

```bash
kubectl create job my-job --image=busybox -- echo "hello"
kubectl get jobs
kubectl describe job my-job
kubectl logs job/my-job
kubectl delete job my-job
```

`--` ke baad container ki command. `logs job/my-job` mein Pod ka naam dhoondne ki zaroorat nahi. Aur `delete job` uske Pods aur unke logs bhi hata deta hai.

### 7. CronJob: Doodhwala

> 🖥️ **Screen:** [13-cronjob-flow.gif](../images/13-cronjob-flow.gif)

Rishta yaad rakho: **CronJob banata hai Job, Job banata hai Pod.** Dada, papa, beta.

Kaam: raat ka backup, reports, scheduled emails, purane logs ki safai, aur periodic sync.

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: backup-cronjob
spec:
  schedule: "0 2 * * *"
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: my-backup-tool
            command: ["/bin/sh", "-c", "run-backup.sh"]
          restartPolicy: OnFailure
```

`jobTemplate` ke andar poora Job hai, aur uske andar Pod ka template. Isliye do baar `spec`, `template`, `spec`. Yahan indentation sabse zyada galat hoti hai!

```bash
kubectl apply -f backup-cronjob.yaml
kubectl get cronjobs
kubectl get jobs
kubectl get pods
```

### 8. Cron ki bhasha

> 🖥️ **Screen:** ye diagram dikhao aur ungli se samjhao

```text
┌───────────── minute (0 - 59)
│ ┌───────────── hour (0 - 23)
│ │ ┌───────────── day of month (1 - 31)
│ │ │ ┌───────────── month (1 - 12)
│ │ │ │ ┌───────────── day of week (0 - 6) (Sunday=0)
│ │ │ │ │
* * * * *
```

Paanch star, paanch sawaal: kaunsa minute, kaunsa ghanta, kaunsi tareekh, kaunsa mahina, kaunsa din.

- `* * * * *`: har minute
- `*/5 * * * *`: har 5 minute
- `0 * * * *`: har ghante, theek ghante par
- `0 2 * * *`: roz raat 2 baje
- `0 0 * * 0`: har Sunday, midnight
- `0 9 1 * *`: har mahine ki 1 tareekh, subah 9 baje

⚠️ Raat ke 2 baje, par kahan ke 2? Default mein controller manager ka timezone, jo aksar UTC hota hai. India ke liye `spec` mein `timeZone: "Asia/Kolkata"` likho.

🗣️ Har Monday subah 9 baje ka schedule likho. Type in the chat!

> 🎤 **Cue:** 15 second ruko. Answer: `0 9 * * 1`.

### 9. CronJob ki settings

```yaml
spec:
  schedule: "*/10 * * * *"
  concurrencyPolicy: Forbid
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 1
```

- `schedule`: kab.
- `jobTemplate`: kya.
- `concurrencyPolicy`: purana Job chal raha hai aur naye ka time aa gaya, toh?
- `startingDeadlineSeconds`: time miss hua toh kitni der tak late start allowed hai.
- `successfulJobsHistoryLimit`: kitne pass Jobs rakhne hain. Default 3.
- `failedJobsHistoryLimit`: kitne fail. Default 1.
- `suspend`: `true` karo toh pause.

**Concurrency policy** ke teen options:

- `Allow`: dono chalne do. Default.
- `Forbid`: purana chal raha hai toh naya skip.
- `Replace`: purane ko hatao, naya chalao.

Backup ke liye `Forbid` achha hai. Do backup ek saath same file par likhenge toh musibat!

### 10. CronJob ki commands

```bash
kubectl create cronjob my-cronjob --image=busybox --schedule="*/1 * * * *" -- echo "hello"
kubectl get cronjobs
kubectl describe cronjob my-cronjob
kubectl get jobs --watch

# Abhi ke abhi chalao, schedule ka wait nahi
kubectl create job manual-run --from=cronjob/my-cronjob

# Pause aur resume
kubectl patch cronjob my-cronjob -p '{"spec":{"suspend":true}}'
kubectl patch cronjob my-cronjob -p '{"spec":{"suspend":false}}'

# ⚠️ Ye CronJob ke saath uske Jobs aur Pods bhi hatata hai
kubectl delete cronjob my-cronjob
```

`--from=cronjob/` wali command golden hai. Naya backup CronJob banaya? Raat 2 baje tak wait mat karo, abhi test karo.

## 💻 Practical / Terminal Touch

```bash
kubectl create cronjob namaste --image=busybox --schedule="* * * * *" -- echo "Namaste Kubernetes"
kubectl create job test-abhi --from=cronjob/namaste
kubectl wait --for=condition=complete job/test-abhi --timeout=60s
kubectl logs job/test-abhi
kubectl delete cronjob namaste
kubectl get jobs
```

Expected result: logs mein "Namaste Kubernetes". Aur CronJob delete karne ke baad uske Jobs bhi thodi der mein gayab, `test-abhi` bhi.

## 🎯 Summary & Outro

Quick recap question: database migration ek baar chalani hai. Job ya CronJob? Aur roz raat ka backup? Comment karo.

> 🎤 **Cue:** Answer: migration Job, backup CronJob.

Aaj humne Jobs, completions, parallelism, failure handling, CronJobs aur cron syntax cover kar liya hai.

**Accha automation wahi hai jo raat 2 baje kaam kare, taaki aapko raat 2 baje uthna na pade.**

Agle video mein Kubernetes networking: Services aur DNS. Like, subscribe, milte hain!
