// vars/preProdPipeline.groovy
// Jenkins Shared Library — Pre-Prod Pipeline
// Triggered by: merge to 'main' branch

def call() {
    pipeline {
        agent any

        environment {
            MLFLOW_TRACKING_URI = "http://localhost:5000"
            MODEL_NAME          = "iris-random-forest"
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
                    sh 'python3 -m pip install -r requirements.txt --quiet'
                }
            }

            stage('Load Challenger Model') {
                steps {
                    // Log & register model from Challenger alias → assign Challenger-pre-test
                    sh '''
                        FROM_ALIAS=Challenger TO_ALIAS=Challenger-pre-test python3 src/promote.py
                    '''
                }
            }

            stage('Model Deploy (Pre-Prod)') {
                steps {
                    sh '''
                        pkill -f "python3 src/deploy.py" || true
                        MODEL_ALIAS=Challenger-pre-test DEPLOY_PORT=8081 nohup python3 src/deploy.py > deploy_preprod.log 2>&1 &
                        sleep 5
                        echo "Pre-prod model server started on port 8081"
                    '''
                }
            }

            stage('Model Test') {
                steps {
                    script {
                        def result = sh(
                            script: 'MODEL_ALIAS=Challenger-pre-test python3 src/test.py',
                            returnStatus: true
                        )
                        env.TEST_PASSED = (result == 0) ? "true" : "false"
                        if (result != 0) {
                            currentBuild.result = 'FAILURE'
                        }
                    }
                }
            }

            stage('Update Alias to Challenger-post-test') {
                when {
                    expression { env.TEST_PASSED == "true" }
                }
                steps {
                    sh '''
                        FROM_ALIAS=Challenger-pre-test TO_ALIAS=Challenger-post-test python3 src/promote.py
                        echo "Model alias updated to Challenger-post-test ✅"
                    '''
                }
            }
        }

        post {
            success {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "✅ [PRE-PROD] Pipeline Passed - Build #${BUILD_NUMBER}",
                    body: """
Pre-Prod Pipeline SUCCESS
Build: ${BUILD_NUMBER}
Branch: ${env.BRANCH_NAME}
Model promoted: Challenger → Challenger-pre-test → Challenger-post-test
Ready for production release tag.
                    """
                )
            }
            failure {
                emailext(
                    to: "${env.NOTIFY_EMAIL ?: 'team@example.com'}",
                    subject: "❌ [PRE-PROD] Pipeline Failed - Build #${BUILD_NUMBER}",
                    body: """
Pre-Prod Pipeline FAILED
Build: ${BUILD_NUMBER}
Branch: ${env.BRANCH_NAME}
Model did NOT pass pre-prod tests. NOT promoted to Challenger-post-test.
Check Jenkins console for details.
                    """
                )
            }
        }
    }
}
