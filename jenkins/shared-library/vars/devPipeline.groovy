// vars/devPipeline.groovy
// Jenkins Shared Library — Dev Pipeline
// Triggered by: push to 'dev' branch

def call() {
    pipeline {
        agent any

        environment {
            MLFLOW_TRACKING_URI = "http://localhost:5000"
            MODEL_NAME          = "iris-random-forest"
            MODEL_ALIAS         = "Challenger"
            ACCURACY_THRESHOLD  = "0.90"
        }

        stages {

            stage('Checkout') {
                steps {
                    checkout scm
                }
            }

            stage('Setup Environment') {
                steps {
                    sh '''
                        python3 -m pip install -r requirements.txt --quiet
                    '''
                }
            }

            stage('Data Ingest') {
                steps {
                    sh 'python3 src/ingest.py'
                }
            }

            stage('Model Train') {
                steps {
                    sh 'python3 src/train.py'
                }
            }

            stage('Model Deploy') {
                steps {
                    // Start model server in background (dev environment)
                    sh '''
                        pkill -f "python3 src/deploy.py" || true
                        MODEL_ALIAS=Challenger nohup python3 src/deploy.py > deploy_dev.log 2>&1 &
                        sleep 5
                        echo "Dev model server started"
                    '''
                }
            }

            stage('Model Test') {
                steps {
                    script {
                        def result = sh(
                            script: 'MODEL_ALIAS=Challenger python3 src/test.py',
                            returnStatus: true
                        )
                        env.TEST_PASSED = (result == 0) ? "true" : "false"
                        if (result != 0) {
                            currentBuild.result = 'FAILURE'
                        }
                    }
                }
            }
        }

        post {
            success {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "✅ [DEV] Pipeline Passed - Build #${BUILD_NUMBER}",
                    body: """
Dev Pipeline SUCCESS
Build: ${BUILD_NUMBER}
Branch: ${env.BRANCH_NAME}
Model alias 'Challenger' registered in MLflow.
                    """
                )
            }
            failure {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "❌ [DEV] Pipeline Failed - Build #${BUILD_NUMBER}",
                    body: """
Dev Pipeline FAILED
Build: ${BUILD_NUMBER}
Branch: ${env.BRANCH_NAME}
Check Jenkins console for details.
                    """
                )
            }
        }
    }
}
