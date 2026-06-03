# Counter App Helm + Jenkins CI/CD

This repository contains a simple Flask counter app, a Docker image, a custom Helm chart, and a Jenkins pipeline that deploys to a local kind cluster.

## App endpoints

- `GET /` - app info
- `GET /count` - current counter value
- `POST /increment` - increment the counter
- `POST /reset` - reset the counter
- `GET /healthz` - health check

## Local deploy to kind

```bash
docker build -t counter-app:local .
kind load docker-image counter-app:local --name counter-app
helm upgrade --install counter-app charts/counter-app \
  --namespace counter-app \
  --create-namespace \
  --set image.repository=counter-app \
  --set image.tag=local \
  --set image.pullPolicy=IfNotPresent
kubectl rollout status deployment/counter-app -n counter-app
```

Test it:

```bash
kubectl port-forward svc/counter-app -n counter-app 8080:80
curl http://localhost:8080/count
curl -X POST http://localhost:8080/increment
```

## Jenkins prerequisites

Install these tools on the Jenkins agent that runs the pipeline:

- Docker
- kind
- kubectl
- Helm

The Jenkins agent must be able to access the Docker daemon and your local kind cluster kubeconfig. The default pipeline assumes your kind cluster is named `counter-app`.

## Jenkins pipeline

The `Jenkinsfile` performs:

1. Checkout
2. Docker build
3. Load image into kind
4. Helm chart lint
5. Helm upgrade/install
6. Kubernetes rollout verification

If your kind cluster has a different name, update `KIND_CLUSTER` in the `Jenkinsfile`.
