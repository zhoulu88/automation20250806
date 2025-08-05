pipeline {
    agent any
    
    environment {
        PYTHON_VERSION = '3.9'
        VENV_NAME = 'venv'
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Setup Environment') {
            steps {
                script {
                    // 创建虚拟环境
                    sh "python -m venv ${VENV_NAME}"
                    sh "source ${VENV_NAME}/bin/activate && pip install --upgrade pip"
                    sh "source ${VENV_NAME}/bin/activate && pip install -r requirements.txt"
                }
            }
        }
        
        stage('Create Test Template') {
            steps {
                script {
                    sh "source ${VENV_NAME}/bin/activate && python run_tests.py --create-template"
                }
            }
        }
        
        stage('Run Tests') {
            steps {
                script {
                    // 运行pytest测试
                    sh "source ${VENV_NAME}/bin/activate && pytest examples/ -v --junitxml=reports/junit.xml"
                    
                    // 运行Excel测试（如果有Excel文件）
                    sh "source ${VENV_NAME}/bin/activate && python run_tests.py --excel test_cases.xlsx --report --notify"
                }
            }
        }
        
        stage('Generate Allure Report') {
            steps {
                script {
                    sh "source ${VENV_NAME}/bin/activate && allure generate reports/allure-results --clean -o reports/allure-report"
                }
            }
        }
    }
    
    post {
        always {
            // 发布测试报告
            publishHTML([
                allowMissing: false,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'HTML Test Report'
            ])
            
            // 发布JUnit报告
            junit 'reports/junit.xml'
            
            // 发布Allure报告
            allure([
                includeProperties: false,
                jdk: '',
                properties: [],
                reportBuildPolicy: 'ALWAYS',
                results: [[path: 'reports/allure-results']]
            ])
        }
        
        success {
            echo '测试执行成功！'
        }
        
        failure {
            echo '测试执行失败！'
        }
        
        cleanup {
            // 清理工作空间
            cleanWs()
        }
    }
} 