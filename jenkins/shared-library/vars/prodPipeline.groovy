// vars/prodPipeline.groovy
// Jenkins Shared Library — Production Pipeline
// Triggered by: release tag (e.g., v1.0.0) on a commit

def call() {
    pipeline {
        agent any

        environment {
            MLFLOW_TRACKING_URI = "http://localhost:5000"
            MODEL_NAME          = "iris-random-forest"
        }

        stages {

            stage('Checkout') {
                steps {
                    checkout scm
                }
            }

            stage('Setup Environment') {
                steps {
                    sh 'python3 -m pip install -r requirements.txt --quiet'
                }
            }

            stage('Load Challenger-post-test Model') {
                steps {
                    // Promote Challenger-post-test → Champion
                    sh '''
                        FROM_ALIAS=Challenger-post-test TO_ALIAS=Champion python3 src/promote.py
                        echo "Model alias updated to Champion ✅"
                    '''
                }
            }

            stage('Deploy Champion Model (Production)') {
                steps {
                    sh '''
                        pkill -f "python3 src/deploy.py" || true
                        MODEL_ALIAS=Champion DEPLOY_PORT=8082 nohup python3 src/deploy.py > deploy_prod.log 2>&1 &
                        sleep 5
                        echo "Production model server started on port 8082 with Champion alias"
                    '''
                }
            }

            stage('Smoke Test Production') {
                steps {
                    sh '''
                        sleep 3
                        curl -s -X POST http://localhost:8082/predict \
                            -H "Content-Type: application/json" \
                            -d '{"features": [[5.1, 3.5, 1.4, 0.2]]}' \
                        && echo "\\n[prod] Smoke test passed ✅" \
                        || (echo "[prod] Smoke test FAILED ❌" && exit 1)
                    '''
                }
            }
        }

        post {
            success {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "🚀 [PROD] Model Deployed to Production - Tag: ${env.TAG_NAME}",
                    body: """
Production Deployment SUCCESS
Tag: ${env.TAG_NAME}
Build: ${BUILD_NUMBER}
Model: Champion alias is now LIVE on port 8082.
All tests passed. Model is serving production traffic.
                    """
                )
            }
            failure {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "❌ [PROD] Deployment FAILED - Tag: ${env.TAG_NAME}",
                    body: """
Production Deployment FAILED
Tag: ${env.TAG_NAME}
Build: ${BUILD_NUMBER}
Production deployment failed. Previous Champion model still running.
Immediate action required!
                    """
                )
            }
        }
    }
}
