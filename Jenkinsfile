pipeline {
    agent any
    environment {
        APP_NAME     = 'counter-app'
        RELEASE_NAME = 'counter-app'
        NAMESPACE    = 'counter-app'
        KIND_CLUSTER = 'counter-app'
        IMAGE_TAG    = "${env.BUILD_NUMBER ?: 'local'}"
        IMAGE_NAME   = "${APP_NAME}:${IMAGE_TAG}"
        KUBECONFIG   = '/var/jenkins_home/kind-kubeconfig.yaml'
        HELM_CHART   = '/var/jenkins_home/charts/counter-app'
    }
    stages {
        stage('Build Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME} .'
            }
        }
        stage('Load Image Into kind') {
            steps {
                sh 'kind load docker-image ${IMAGE_NAME} --name ${KIND_CLUSTER}'
            }
        }
        stage('Lint Helm Chart') {
            steps {
                sh 'helm lint ${HELM_CHART}'
            }
        }
        stage('Deploy With Helm') {
            steps {
                sh '''
                    helm upgrade --install ${RELEASE_NAME} ${HELM_CHART} \
                        --namespace ${NAMESPACE} \
                        --create-namespace \
                        --set image.repository=${APP_NAME} \
                        --set image.tag=${IMAGE_TAG} \
                        --set image.pullPolicy=IfNotPresent \
                        --kubeconfig ${KUBECONFIG}
                '''
            }
        }
        stage('Verify Rollout') {
            steps {
                sh 'kubectl rollout status deployment/${RELEASE_NAME} -n ${NAMESPACE} --timeout=120s --kubeconfig ${KUBECONFIG}'
                sh 'kubectl get all -n ${NAMESPACE} --kubeconfig ${KUBECONFIG}'
            }
        }
    }
    post {
        always {
            sh 'helm status ${RELEASE_NAME} -n ${NAMESPACE} --kubeconfig ${KUBECONFIG} || true'
        }
    }
}