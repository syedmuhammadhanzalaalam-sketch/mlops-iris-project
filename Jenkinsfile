// Jenkinsfile — Multi-Branch Pipeline Entry Point
// Place this file in the ROOT of your repository.
//
// Branch logic:
//   dev branch    → devPipeline()     (from shared library)
//   main branch   → preProdPipeline() (from shared library)
//   release tag   → prodPipeline()    (from shared library)

@Library('mlops-shared-library') _   // Name must match what you set in Jenkins

// Determine which pipeline to run based on branch/tag
if (env.TAG_NAME && env.TAG_NAME ==~ /v\d+\.\d+\.\d+/) {
    // Release tag like v1.0.0 → Production
    echo "🚀 Release tag detected: ${env.TAG_NAME} → Running PROD pipeline"
    prodPipeline()

} else if (env.BRANCH_NAME == 'main') {
    // Merge to main → Pre-production
    echo "🔄 Main branch detected → Running PRE-PROD pipeline"
    preProdPipeline()

} else if (env.BRANCH_NAME == 'dev') {
    // Push to dev → Development
    echo "🛠️ Dev branch detected → Running DEV pipeline"
    devPipeline()

} else {
    // Any other branch — just print a message (no pipeline runs)
    pipeline {
        agent any
        stages {
            stage('Skip') {
                steps {
                    echo "Branch '${env.BRANCH_NAME}' is not configured. Skipping."
                }
            }
        }
    }
}
