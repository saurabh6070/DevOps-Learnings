# 🩺 Liveness, Readiness & Startup Probes


---

## 💓 Liveness Probe
Checks whether a container is **still running properly**.

![Animated flow: the kubelet checks a container, gets a healthy answer, then several failures in a row, and restarts the container](images/11-liveness-probe.gif)

*A failing liveness probe restarts the container*

1. Every periodSeconds the kubelet sends the probe, here an HTTP request.
2. A 2xx or 3xx answer means the container is healthy. Nothing changes.
3. Later the application is stuck. The probe times out or returns an error.
4. The kubelet counts the failures until they reach failureThreshold, which is 3 by default.
5. It then stops the container and starts it again in the same Pod.

- If it fails, the kubelet **restarts** the container.
- Use it to recover from deadlocks or stuck processes.

- Example 1 : - A basic HTTP probe for simple apps.
```
apiVersion: v1
kind: Pod
metadata:
  name: basic-liveness-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    livenessProbe:
      httpGet:
        path: /
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 10
```

- httpGet: Sends an HTTP GET request to / on port 80.
- initialDelaySeconds: Waits 5 seconds before starting checks.
- periodSeconds: Runs the probe every 10 seconds.

- Example 2 : - A complex exec probe with custom thresholds for fine-grained control.
```
apiVersion: v1
kind: Pod
metadata:
  name: advanced-liveness-pod
spec:
  containers:
  - name: myapp
    image: busybox:latest
    args:
    - /bin/sh
    - -c
    - "while true; do sleep 30; done"
    livenessProbe:
      exec:
        command:
        - sh
        - -c
        - |
          if [ -f /tmp/healthy ]; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 10
      periodSeconds: 5
      timeoutSeconds: 2
      failureThreshold: 3
      successThreshold: 1
```

- exec: Runs a shell command inside the container.
- The probe checks if /tmp/healthy exists. If not, it fails.
- timeoutSeconds: Probe must finish within 2 seconds.
- failureThreshold: After 3 consecutive failures, Kubernetes restarts the container.
- successThreshold: One success is enough to mark it healthy again.


---

## ✅ Readiness Probe
Checks whether a container is **ready to receive traffic**.

![Animated flow: a Service sends traffic to two Pods; when Pod 2 fails its readiness probe it gets no traffic, and it is added back when it recovers](images/11-readiness-probe.gif)

*A failing readiness probe stops traffic but does not restart anything*

1. Clients call the Service, not the Pods.
2. While both Pods are ready, both receive traffic.
3. Pod 2 fails its readiness probe, perhaps because its database is slow.
4. Pod 2 is taken out of the Service's endpoints. Pod 1 gets all the traffic.
5. The kubelet keeps probing. Pod 2 answers again.
6. Pod 2 is added back and receives traffic. It was never restarted.

- If it fails, the Pod is **removed from Service endpoints** (no restart).
- Use it during startup, warm-up, or temporary dependency issues.
- Example 1 : - Check if the container is ready to serve traffic by responding to HTTP requests.
```
apiVersion: v1
kind: Pod
metadata:
  name: basic-readiness-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    readinessProbe:
      httpGet:
        path: /
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 10
```

- httpGet: Sends an HTTP GET request to / on port 80.
- initialDelaySeconds: Waits 5 seconds before starting checks.
- periodSeconds: Runs the probe every 10 seconds.
- If the probe fails, the pod is marked not ready and removed from Service endpoints.

- Example 2 : - 
```
apiVersion: v1
kind: Pod
metadata:
  name: advanced-readiness-pod
spec:
  containers:
  - name: myapp
    image: busybox:latest
    args:
    - /bin/sh
    - -c
    - "while true; do sleep 30; done"
    readinessProbe:
      tcpSocket:
        port: 8080
      exec:
        command:
        - sh
        - -c
        - |
          if curl -s http://localhost:8080/healthz | grep "ready"; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 15
      periodSeconds: 5
      timeoutSeconds: 3
      failureThreshold: 5
      successThreshold: 2
```

- tcpSocket: Ensures port 8080 is open.
- exec: Runs a shell command inside the container to check /healthz endpoint for "ready".
- timeoutSeconds: Probe must finish within 3 seconds.
- failureThreshold: After 5 consecutive failures, pod is marked not ready.
= successThreshold: Requires 2 consecutive successes before marking pod ready again.



## 🚀 Startup Probe
Checks whether a **slow-starting container** has finished initializing.

![Animated flow: only the startup probe runs at first; when it succeeds, the liveness and readiness probes take over](images/11-startup-probe.gif)

*The startup probe holds back the other two*

1. The container starts. Only the startup probe runs; the other two are off.
2. It may fail many times while the application boots. That is expected.
3. After its first success the startup probe stops, and the liveness probe begins.
4. The readiness probe begins too, and decides when traffic may arrive.
5. If it never succeeds within failureThreshold x periodSeconds, the container is restarted.

- Disables liveness/readiness checks until it succeeds, avoiding premature restarts.
- Use for apps with long boot times (legacy apps, large cache warm-up).
- Once it succeeds once, it's never checked again.

- Example 1 :- HTTP Startup Probe
```
apiVersion: v1
kind: Pod
metadata:
  name: basic-startup-pod
spec:
  containers:
  - name: myapp
    image: nginx:latest
    ports:
    - containerPort: 80
    startupProbe:
      httpGet:
        path: /
        port: 80
      failureThreshold: 30
      periodSeconds: 10
```

- httpGet: Sends an HTTP GET request to / on port 80.
- failureThreshold: 30 → allows up to 30 failed attempts.
= periodSeconds: 10 → checks every 10 seconds.
= This means the container has up to 5 minutes (30 × 10s) to start before being killed.


- Example 2 :- Exec Startup Probe with Long Initialization
```
apiVersion: v1
kind: Pod
metadata:
  name: advanced-startup-pod
spec:
  containers:
  - name: myapp
    image: busybox:latest
    args:
    - /bin/sh
    - -c
    - "sleep 200; touch /tmp/started; tail -f /dev/null"
    startupProbe:
      exec:
        command:
        - sh
        - -c
        - |
          if [ -f /tmp/started ]; then
            exit 0
          else
            exit 1
          fi
      initialDelaySeconds: 5
      periodSeconds: 10
      timeoutSeconds: 3
      failureThreshold: 40
```

- exec: Runs a shell command inside the container.
- Checks if /tmp/started exists (created after 200s).
- failureThreshold: 40 × periodSeconds: 10s = 400s → gives the app ~6.5 minutes to finish initialization.
- If the probe succeeds, Kubernetes switches to liveness probe and readiness probe checks.


## 🔍 Probe Mechanisms
- **HTTP GET** — success on 2xx/3xx response
- **TCP Socket** — success if port is open
- **Exec Command** — success if command exits with `0`

## ⚙️ Key Fields
`initialDelaySeconds`, `periodSeconds`, `timeoutSeconds`, `failureThreshold`, `successThreshold`

## 📌 Quick Rule
- **Startup → "Has it finished booting? Wait before checking anything else."**
- **Liveness → "Is it alive? Restart if not."**
- **Readiness → "Is it ready? Pause traffic if not."**
