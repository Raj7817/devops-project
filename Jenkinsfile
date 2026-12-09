pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'rajramugade/devops-app'
        IMAGE_TAG    = "${env.BUILD_NUMBER}"
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t $DOCKER_IMAGE:$IMAGE_TAG -t $DOCKER_IMAGE:latest .'
            }
        }

        stage('Test Image') {
            steps {
                sh '''
                    docker rm -f ci-test || true
                    docker run -d --name ci-test $DOCKER_IMAGE:$IMAGE_TAG
                    sleep 5
                    docker exec ci-test python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"
                '''
            }
            post {
                always {
                    sh 'docker rm -f ci-test || true'
                }
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push $DOCKER_IMAGE:$IMAGE_TAG
                        docker push $DOCKER_IMAGE:latest
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    sed "s|IMAGE_PLACEHOLDER|$DOCKER_IMAGE:$IMAGE_TAG|" k8s/deployment.yaml | kubectl apply -f -
                    kubectl apply -f k8s/service.yaml

                    if kubectl get crd servicemonitors.monitoring.coreos.com > /dev/null 2>&1; then
                        kubectl apply -f k8s/servicemonitor.yaml
                    else
                        echo "Prometheus not installed yet - skipping ServiceMonitor"
                    fi

                    kubectl rollout status deployment/devops-app --timeout=180s
                '''
            }
        }
    }

    post {
        success {
            echo "Build #${env.BUILD_NUMBER} deployed successfully!"
        }
        failure {
            echo 'Pipeline failed. Check the stage logs above.'
        }
        always {
            sh 'docker logout || true'
            sh 'docker image prune -f || true'
        }
    }
}
