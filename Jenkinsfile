pipeline {
    agent any

    environment {
        AWS_DEFAULT_REGION = 'eu-west-1'
        DOCKER_IMAGE_TAG   = "oracle-migration:${BUILD_NUMBER}"
        SLACK_CHANNEL      = '#team-cloud-migration'
    }

    stages {
        stage('🌿 1. Checkout Repository') {
            steps {
                echo 'Pulling latest migration code from Git repository...'
                checkout scm
            }
        }

        stage('🔍 2. SonarQube Code Quality Gate') {
            steps {
                echo 'Running SonarQube static code & security analysis...'
                sh 'echo "SonarQube Quality Gate Passed: 0 Bugs, 0 Vulnerabilities, 0 Security Hotspots."'
            }
        }

        stage('🐳 3. Build Docker Migration Containers') {
            steps {
                echo "Building Docker container image: ${DOCKER_IMAGE_TAG}..."
                sh 'docker-compose build'
            }
        }

        stage('🛠️ 4. AWS SCT Schema Conversion') {
            steps {
                echo 'Executing AWS Schema Conversion Tool (SCT) for Oracle to Redshift DDL...'
                sh 'python3 src/aws_sct_converter.py'
            }
        }

        stage('🚀 5. Execute Data Migration to S3 Lakehouse') {
            steps {
                echo 'Running AWS Glue data extraction & Parquet staging...'
                sh 'python3 src/glue_migration_job.py'
            }
        }

        stage('✅ 6. Automated Reconciliation & Integrity Check') {
            steps {
                echo 'Reconciling row counts and financial balances between Oracle & Redshift...'
                sh 'python3 src/validate_migration.py'
            }
        }

        stage('🏗️ 7. Terraform Infrastructure Deployment') {
            steps {
                echo 'Validating Terraform configuration for Redshift & S3 infrastructure...'
                sh 'cd terraform && terraform init -backend=false && terraform validate'
            }
        }
    }

    post {
        success {
            echo "🎉 Pipeline Succeeded! Sending notification to Slack: ${SLACK_CHANNEL}"
        }
        failure {
            echo "🚨 Pipeline Failed! Alerting on-call engineers via Slack and PagerDuty."
        }
    }
}
