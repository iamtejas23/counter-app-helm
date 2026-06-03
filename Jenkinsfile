pipeline {
    agent any

    environment {
        AWS_REGION      = 'us-east-1'
        ECR_REGISTRY    = '069176179632.dkr.ecr.us-east-1.amazonaws.com'
        ECR_REPO        = 'counter-app'
        IMAGE_TAG       = "${env.BUILD_NUMBER}"
        EKS_CLUSTER     = 'counter-app'
        NAMESPACE       = 'counter-app'
        RELEASE_NAME    = 'counter-app'
        HELM_CHART      = 'charts/counter-app'
    }

    stages {

        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/iamtejas23/counter-app-helm.git'
            }
        }

        stage('Build Image') {
            steps {
                sh '''
                    docker build -t ${ECR_REGISTRY}/${ECR_REPO}:${IMAGE_TAG} .
                    docker tag ${ECR_REGISTRY}/${ECR_REPO}:${IMAGE_TAG} \
                               ${ECR_REGISTRY}/${ECR_REPO}:latest
                '''
            }
        }

        stage('Push to ECR') {
            steps {
                sh '''
                    aws ecr get-login-password --region ${AWS_REGION} | \
                        docker login --username AWS --password-stdin ${ECR_REGISTRY}
                    docker push ${ECR_REGISTRY}/${ECR_REPO}:${IMAGE_TAG}
                    docker push ${ECR_REGISTRY}/${ECR_REPO}:latest
                '''
            }
        }

        stage('Update kubeconfig') {
            steps {
                sh 'aws eks update-kubeconfig --region ${AWS_REGION} --name ${EKS_CLUSTER}'
            }
        }

        stage('Helm Lint') {
            steps {
                sh 'helm lint ${HELM_CHART}'
            }
        }

        stage('Helm Deploy') {
            steps {
                sh '''
                    helm upgrade --install ${RELEASE_NAME} ${HELM_CHART} \
                        --namespace ${NAMESPACE} \
                        --create-namespace \
                        --set image.repository=${ECR_REGISTRY}/${ECR_REPO} \
                        --set image.tag=${IMAGE_TAG} \
                        --set image.pullPolicy=Always
                '''
            }
        }

        stage('Verify Rollout') {
            steps {
                sh '''
                    kubectl rollout status deployment/${RELEASE_NAME} \
                        -n ${NAMESPACE} --timeout=120s
                    kubectl get all -n ${NAMESPACE}
                '''
            }
        }
    }

    post {
        success {
            echo "✅ Deployed counter-app:${env.BUILD_NUMBER} to EKS!"
        }
        failure {
            echo "❌ Pipeline failed — check logs above"
        }
        always {
            sh 'helm status ${RELEASE_NAME} -n ${NAMESPACE} || true'
            // Clean up local docker images to save disk space
            sh 'docker rmi ${ECR_REGISTRY}/${ECR_REPO}:${IMAGE_TAG} || true'
        }
    }
}