# ☁️ AWS Solution Architect Study Notes

This folder contains a structured AWS learning path for Solution Architect preparation. The notes are now written in a more practical format with deeper explanations, architecture diagrams, and hands-on lab guidance.

All lessons are in this folder, numbered in study order.

> 💰 The labs can create billable resources. Delete them when you finish.

## 🧭 Part 1: Introduction

| # | Lesson | What it covers |
|---|---|---|
| 01 | [Introduction](01-Introduction.md) | AWS basics, global infrastructure and service categories |

## 🖥️ Part 2: Compute and networking

| # | Lesson | What it covers |
|---|---|---|
| 02 | [EC2-and-Launch-Templates](02-EC2-and-Launch-Templates.md) | Virtual machines and launch templates |
| 03 | [VPC-Subnetting-and-Networking](03-VPC-Subnetting-and-Networking.md) | Networks, subnets, routing and connectivity |

## 💾 Part 3: Storage and databases

| # | Lesson | What it covers |
|---|---|---|
| 04 | [S3-and-Storage-Classes](04-S3-and-Storage-Classes.md) | Object storage and its classes |
| 05 | [RDS-and-DynamoDB](05-RDS-and-DynamoDB.md) | Managed relational and NoSQL databases |

## 🔐 Part 4: Security and identity

| # | Lesson | What it covers |
|---|---|---|
| 06 | [IAM-and-Access-Control](06-IAM-and-Access-Control.md) | Users, roles and policies |
| 07 | [KMS-and-Encryption](07-KMS-and-Encryption.md) | Encryption keys |
| 08 | [WAF-and-Shield](08-WAF-and-Shield.md) | Protecting web applications |

## 🏛️ Part 5: Architecture and resilience

| # | Lesson | What it covers |
|---|---|---|
| 09 | [High-Availability-and-Disaster-Recovery](09-High-Availability-and-Disaster-Recovery.md) | High availability and disaster recovery |
| 10 | [Load-Balancing-and-Auto-Scaling](10-Load-Balancing-and-Auto-Scaling.md) | Spreading traffic and scaling |

## ⚙️ Part 6: Containers and automation

| # | Lesson | What it covers |
|---|---|---|
| 11 | [ECS-EKS-and-Lambda](11-ECS-EKS-and-Lambda.md) | Containers and serverless functions |
| 12 | [CloudFormation-and-Terraform](12-CloudFormation-and-Terraform.md) | Infrastructure as code |
| 13 | [SNS-SQS-and-EventBridge](13-SNS-SQS-and-EventBridge.md) | Messaging and events |

## 📊 Part 7: Observability and cost

| # | Lesson | What it covers |
|---|---|---|
| 14 | [CloudWatch-and-CloudTrail](14-CloudWatch-and-CloudTrail.md) | Monitoring, logs and audit trail |
| 15 | [Cost-Optimization-and-Billing](15-Cost-Optimization-and-Billing.md) | Controlling your bill |

## 🌍 Part 8: Advanced services

| # | Lesson | What it covers |
|---|---|---|
| 16 | [Route53-and-CloudFront](16-Route53-and-CloudFront.md) | DNS and content delivery |
| 17 | [Elastic-Beanstalk-and-Serverless](17-Elastic-Beanstalk-and-Serverless.md) | Managed application platforms |

## 🎯 Part 9: Revision and teaching

| # | Lesson | What it covers |
|---|---|---|
| 18 | [Interview-Questions](18-Interview-Questions.md) | Interview questions |
| 19 | [Teaching-Playbook](19-Teaching-Playbook.md) | How to teach these topics; written for teachers |

## 📚 Study Flow

> 💡 These are the areas the notes used to be grouped into. They match parts 1 to 9 above.

- 01-AWS-Introduction: AWS basics, global infrastructure, and core service categories
- 02-Compute & Networking: EC2, VPC, subnets, routing, and connectivity
- 03-Storage & Databases: S3, EBS, RDS, and DynamoDB
- 04-Security & Identity: IAM, KMS, encryption, and access control
- 05-Architecture & Resilience: HA, DR, load balancing, and auto scaling
- 06-Containers & Automation: ECS, EKS, Lambda, CloudFormation, and Terraform
- 07-Observability & Costing: CloudWatch, CloudTrail, monitoring, and cost optimization
- 08-Advanced AWS Services: Route 53, CloudFront, Elastic Beanstalk, and serverless services
- 10-Exam Prep & Misc: interview questions and revision notes

## 🎯 Goal

These notes are meant to help you understand AWS services, compare them properly, and prepare for interviews and architect-level discussions.

## ✨ What was improved
- detailed theory instead of short notes
- icon-based headings for easier reading
- Mermaid diagrams to explain architecture patterns
- practical sections with manual lab steps
- Terraform examples for provisioning core resources
- teaching-friendly instructions that walk students through each action clearly

## 🧭 Recommended Learning Order
1. Start with AWS introduction and core concepts
2. Move into compute, networking, and storage
3. Learn security and identity controls
4. Study architecture patterns and resilience
5. Practice with Terraform and real-world lab scenarios

## 📚 Expanded Topic Coverage
The notes now also include guidance for commonly taught services such as:
- SNS, SQS, and EventBridge
- WAF and Shield
- CloudWatch alarms, logs, and dashboards
- IAM, KMS, and access control
- VPC networking, route tables, and NAT
- EC2, S3, RDS, and DynamoDB

## 🧑‍🏫 Teaching Playbook
For teaching these topics effectively, use this simple pattern for each service:
1. Explain the concept in simple language.
2. Show the architecture diagram.
3. Walk through the manual lab step by step.
4. Reinforce the point with a real-world example.
5. Show a Terraform example for automation.
6. Finish with interview-style questions and common mistakes.

A ready reference for this pattern is available in [AWS/10-Exam Prep & Misc/02-Teaching-Playbook.md](19-Teaching-Playbook.md).
