---
sidebar_label: AWS
title: AWS
---

**WARNING: READ THE FOLLOWING, AND USE WITH CAUTION**

Smithy4s provides functions to create AWS clients from generated code. As of 0.18, Smithy4s supports (at least partially) all AWS protocols that are publicly documented.

Our implementation of the AWS protocols is tested against the official [compliance-tests](https://github.com/smithy-lang/smithy/tree/main/smithy-aws-protocol-tests/model), which gives us a reasonable level of confidence that most of the (de)serialisation logic involved when communicating with AWS is correct. Our implementation of the AWS signature algorithm (which is required for AWS to authenticate requests) is tested against the Java implementation used by the official AWS SDK.

### What is missing ?

* streaming operations (such as S3 `putObject`, `getObject`, or Kinesis' `subscribeToShard`) are currently unsupported.
* [service-specific customisations](https://smithy.io/2.0/aws/customizations/index.html)  are currently unsupported.
* **users should not use smithy4s to get data into/out of AWS S3**

### Note on pre-built artifacts

We (the Smithy4s maintainers) **do not** intend to publish pre-generated artifacts containing the AWS clients, there's a lot of nuance there and maintainance burden that we do not have the capacity to assume. In particular, backward binary compatibility of the generated code is impossible to guarantee at this time.

## Setup

### SBT

In `build.sbt`

```scala
libraryDependencies ++= Seq(
  // or smithy4s-aws-kernel if you want the minimal compilable unit
  "com.disneystreaming.smithy4s" %% "smithy4s-aws-http4s" % smithy4sVersion.value
)
// The `AWS` object contains a list of references to artifacts that contain specifications to AWS services.
smithy4sAwsSpecs ++= Seq(AWS.dynamodb)
```

Alternatively, you can depend on the official AWS model artifacts directly :

```scala
libraryDependencies ++= Seq(
  // version sourced from the plugin
  "com.disneystreaming.smithy4s" %% "smithy4s-aws-http4s" % smithy4sVersion.value,
  "software.amazon.api.models" % "dynamodb" % AWS.dynamodb._2 % Smithy4s
)
```

Note: each AWS service has its own independent version. The `AWS` object in the plugin provides per-service coordinates as `(name, version)` tuples.

### Mill

In `build.sc`

```scala
import $ivy.`com.disneystreaming.smithy4s::smithy4s-mill-codegen-plugin::0.19.0`
import smithy4s.codegen.mill._

object foo extends Smithy4sModule {
  override def scalaVersion = "2.13.18"
  override def ivyDeps = Agg(
    ivy"com.disneystreaming.smithy4s::smithy4s-aws-http4s:${smithy4sVersion()}",
  )
  override def smithy4sAwsSpecs = T(Seq(AWS.dynamodb))
}
```


## Example usage

In your Scala code:

```scala
import cats.effect._
import org.http4s.ember.client.EmberClientBuilder

import smithy4s.aws._ // AWS specific interpreters
import com.amazonaws.dynamodb._ // Generated code from specs.

object Main extends IOApp.Simple {

  def run = resource.use { case (dynamodb) =>
    dynamodb
      .listTables(limit = Some(ListTablesInputLimit(10)))
      .flatMap(IO.println(_))
  }

  val resource: Resource[IO, DynamoDB[IO]] =
    for {
      httpClient <- EmberClientBuilder.default[IO].build
      awsEnv <- AwsEnvironment.default(httpClient, AwsRegion.US_EAST_1)
      dynamodb <- AwsClient(DynamoDB, awsEnv)
    } yield dynamodb

}
```

## Note on where to find the AWS specifications

AWS publishes official Smithy model artifacts to Maven Central under the `software.amazon.api.models` group. Each service has its own artifact and independent version:

* SBT : `"software.amazon.api.models" % s"${service_name}" % version`
* Mill : `ivy"software.amazon.api.models:$service_name:$version"`

The artifacts are sourced from the [aws/api-models-aws](https://github.com/aws/api-models-aws) GitHub repository, which is updated daily.

The `AWS` object provided by the smithy4s plugin contains per-service coordinates as `(name, version)` tuples, so you can write `smithy4sAwsSpecs ++= Seq(AWS.dynamodb)` and the plugin resolves the correct Maven coordinates automatically.

## Service summary

Below you'll find a generated summary of the AWS services and their supported protocols.


### ✅ Supported (at least partially)


### restJson1


#### ✅ accessanalyzer

* sbt: `"software.amazon.api.models" % "accessanalyzer" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:accessanalyzer:1.0.6"`

#### ✅ account

* sbt: `"software.amazon.api.models" % "account" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:account:1.0.3"`

#### ✅ aiops

* sbt: `"software.amazon.api.models" % "aiops" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:aiops:1.0.4"`

#### ✅ amp

* sbt: `"software.amazon.api.models" % "amp" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:amp:1.0.6"`

#### ✅ amplify

* sbt: `"software.amazon.api.models" % "amplify" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:amplify:1.0.3"`

#### ✅ amplifybackend

* sbt: `"software.amazon.api.models" % "amplifybackend" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:amplifybackend:1.0.2"`

#### ✅ amplifyuibuilder

* sbt: `"software.amazon.api.models" % "amplifyuibuilder" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:amplifyuibuilder:1.0.2"`

#### ✅ api-gateway

* sbt: `"software.amazon.api.models" % "api-gateway" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:api-gateway:1.0.7"`

#### ✅ apigatewaymanagementapi

* sbt: `"software.amazon.api.models" % "apigatewaymanagementapi" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:apigatewaymanagementapi:1.0.2"`

#### ✅ apigatewayv2

* sbt: `"software.amazon.api.models" % "apigatewayv2" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:apigatewayv2:1.0.6"`

#### ✅ app-mesh

* sbt: `"software.amazon.api.models" % "app-mesh" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:app-mesh:1.0.2"`

#### ✅ appconfig

* sbt: `"software.amazon.api.models" % "appconfig" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:appconfig:1.0.2"`

#### ✅ appconfigdata

* sbt: `"software.amazon.api.models" % "appconfigdata" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:appconfigdata:1.0.2"`

#### ✅ appfabric

* sbt: `"software.amazon.api.models" % "appfabric" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:appfabric:1.0.2"`

#### ✅ appflow

* sbt: `"software.amazon.api.models" % "appflow" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:appflow:1.0.2"`

#### ✅ appintegrations

* sbt: `"software.amazon.api.models" % "appintegrations" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:appintegrations:1.0.5"`

#### ✅ application-signals

* sbt: `"software.amazon.api.models" % "application-signals" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:application-signals:1.0.7"`

#### ✅ applicationcostprofiler

* sbt: `"software.amazon.api.models" % "applicationcostprofiler" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:applicationcostprofiler:1.0.2"`

#### ✅ appsync

* sbt: `"software.amazon.api.models" % "appsync" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:appsync:1.0.4"`

#### ✅ arc-zonal-shift

* sbt: `"software.amazon.api.models" % "arc-zonal-shift" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:arc-zonal-shift:1.0.3"`

#### ✅ artifact

* sbt: `"software.amazon.api.models" % "artifact" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:artifact:1.0.3"`

#### ✅ auditmanager

* sbt: `"software.amazon.api.models" % "auditmanager" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:auditmanager:1.0.4"`

#### ✅ backup

* sbt: `"software.amazon.api.models" % "backup" % "1.0.12"`
* mill: `ivy"software.amazon.api.models:backup:1.0.12"`

#### ✅ backupsearch

* sbt: `"software.amazon.api.models" % "backupsearch" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:backupsearch:1.0.3"`

#### ✅ batch

* sbt: `"software.amazon.api.models" % "batch" % "1.0.16"`
* mill: `ivy"software.amazon.api.models:batch:1.0.16"`

#### ✅ bedrock

* sbt: `"software.amazon.api.models" % "bedrock" % "1.0.25"`
* mill: `ivy"software.amazon.api.models:bedrock:1.0.25"`

#### ✅ bedrock-agent

* sbt: `"software.amazon.api.models" % "bedrock-agent" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:bedrock-agent:1.0.7"`

#### ✅ bedrock-agent-runtime

* sbt: `"software.amazon.api.models" % "bedrock-agent-runtime" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:bedrock-agent-runtime:1.0.5"`

#### ✅ bedrock-agentcore

* sbt: `"software.amazon.api.models" % "bedrock-agentcore" % "1.0.20"`
* mill: `ivy"software.amazon.api.models:bedrock-agentcore:1.0.20"`

#### ✅ bedrock-agentcore-control

* sbt: `"software.amazon.api.models" % "bedrock-agentcore-control" % "1.0.32"`
* mill: `ivy"software.amazon.api.models:bedrock-agentcore-control:1.0.32"`

#### ✅ bedrock-data-automation

* sbt: `"software.amazon.api.models" % "bedrock-data-automation" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:bedrock-data-automation:1.0.7"`

#### ✅ bedrock-runtime

* sbt: `"software.amazon.api.models" % "bedrock-runtime" % "1.0.17"`
* mill: `ivy"software.amazon.api.models:bedrock-runtime:1.0.17"`

#### ✅ billingconductor

* sbt: `"software.amazon.api.models" % "billingconductor" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:billingconductor:1.0.4"`

#### ✅ braket

* sbt: `"software.amazon.api.models" % "braket" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:braket:1.0.6"`

#### ✅ chatbot

* sbt: `"software.amazon.api.models" % "chatbot" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:chatbot:1.0.2"`

#### ✅ chime

* sbt: `"software.amazon.api.models" % "chime" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:chime:1.0.2"`

#### ✅ chime-sdk-identity

* sbt: `"software.amazon.api.models" % "chime-sdk-identity" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:chime-sdk-identity:1.0.2"`

#### ✅ chime-sdk-media-pipelines

* sbt: `"software.amazon.api.models" % "chime-sdk-media-pipelines" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:chime-sdk-media-pipelines:1.0.2"`

#### ✅ chime-sdk-meetings

* sbt: `"software.amazon.api.models" % "chime-sdk-meetings" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:chime-sdk-meetings:1.0.3"`

#### ✅ chime-sdk-messaging

* sbt: `"software.amazon.api.models" % "chime-sdk-messaging" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:chime-sdk-messaging:1.0.3"`

#### ✅ chime-sdk-voice

* sbt: `"software.amazon.api.models" % "chime-sdk-voice" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:chime-sdk-voice:1.0.3"`

#### ✅ cleanrooms

* sbt: `"software.amazon.api.models" % "cleanrooms" % "1.0.15"`
* mill: `ivy"software.amazon.api.models:cleanrooms:1.0.15"`

#### ✅ cleanroomsml

* sbt: `"software.amazon.api.models" % "cleanroomsml" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:cleanroomsml:1.0.8"`

#### ✅ clouddirectory

* sbt: `"software.amazon.api.models" % "clouddirectory" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:clouddirectory:1.0.2"`

#### ✅ cloudfront-keyvaluestore

* sbt: `"software.amazon.api.models" % "cloudfront-keyvaluestore" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:cloudfront-keyvaluestore:1.0.1"`

#### ✅ cloudsearch-domain

* sbt: `"software.amazon.api.models" % "cloudsearch-domain" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudsearch-domain:1.0.2"`

#### ✅ cloudtrail-data

* sbt: `"software.amazon.api.models" % "cloudtrail-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudtrail-data:1.0.2"`

#### ✅ codeartifact

* sbt: `"software.amazon.api.models" % "codeartifact" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codeartifact:1.0.2"`

#### ✅ codecatalyst

* sbt: `"software.amazon.api.models" % "codecatalyst" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:codecatalyst:1.0.1"`

#### ✅ codeguru-reviewer

* sbt: `"software.amazon.api.models" % "codeguru-reviewer" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codeguru-reviewer:1.0.2"`

#### ✅ codeguru-security

* sbt: `"software.amazon.api.models" % "codeguru-security" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codeguru-security:1.0.2"`

#### ✅ codeguruprofiler

* sbt: `"software.amazon.api.models" % "codeguruprofiler" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codeguruprofiler:1.0.2"`

#### ✅ codestar-notifications

* sbt: `"software.amazon.api.models" % "codestar-notifications" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codestar-notifications:1.0.2"`

#### ✅ cognito-sync

* sbt: `"software.amazon.api.models" % "cognito-sync" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cognito-sync:1.0.2"`

#### ✅ connect

* sbt: `"software.amazon.api.models" % "connect" % "1.0.42"`
* mill: `ivy"software.amazon.api.models:connect:1.0.42"`

#### ✅ connect-contact-lens

* sbt: `"software.amazon.api.models" % "connect-contact-lens" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:connect-contact-lens:1.0.2"`

#### ✅ connectcampaigns

* sbt: `"software.amazon.api.models" % "connectcampaigns" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:connectcampaigns:1.0.2"`

#### ✅ connectcampaignsv2

* sbt: `"software.amazon.api.models" % "connectcampaignsv2" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:connectcampaignsv2:1.0.7"`

#### ✅ connectcases

* sbt: `"software.amazon.api.models" % "connectcases" % "1.0.12"`
* mill: `ivy"software.amazon.api.models:connectcases:1.0.12"`

#### ✅ connecthealth

* sbt: `"software.amazon.api.models" % "connecthealth" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:connecthealth:1.0.1"`

#### ✅ connectparticipant

* sbt: `"software.amazon.api.models" % "connectparticipant" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:connectparticipant:1.0.5"`

#### ✅ controlcatalog

* sbt: `"software.amazon.api.models" % "controlcatalog" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:controlcatalog:1.0.5"`

#### ✅ controltower

* sbt: `"software.amazon.api.models" % "controltower" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:controltower:1.0.4"`

#### ✅ customer-profiles

* sbt: `"software.amazon.api.models" % "customer-profiles" % "1.0.11"`
* mill: `ivy"software.amazon.api.models:customer-profiles:1.0.11"`

#### ✅ databrew

* sbt: `"software.amazon.api.models" % "databrew" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:databrew:1.0.2"`

#### ✅ dataexchange

* sbt: `"software.amazon.api.models" % "dataexchange" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:dataexchange:1.0.4"`

#### ✅ datazone

* sbt: `"software.amazon.api.models" % "datazone" % "1.0.25"`
* mill: `ivy"software.amazon.api.models:datazone:1.0.25"`

#### ✅ deadline

* sbt: `"software.amazon.api.models" % "deadline" % "1.0.15"`
* mill: `ivy"software.amazon.api.models:deadline:1.0.15"`

#### ✅ detective

* sbt: `"software.amazon.api.models" % "detective" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:detective:1.0.2"`

#### ✅ devops-agent

* sbt: `"software.amazon.api.models" % "devops-agent" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:devops-agent:1.0.3"`

#### ✅ devops-guru

* sbt: `"software.amazon.api.models" % "devops-guru" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:devops-guru:1.0.2"`

#### ✅ directory-service-data

* sbt: `"software.amazon.api.models" % "directory-service-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:directory-service-data:1.0.2"`

#### ✅ dlm

* sbt: `"software.amazon.api.models" % "dlm" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:dlm:1.0.3"`

#### ✅ docdb-elastic

* sbt: `"software.amazon.api.models" % "docdb-elastic" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:docdb-elastic:1.0.2"`

#### ✅ drs

* sbt: `"software.amazon.api.models" % "drs" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:drs:1.0.4"`

#### ✅ dsql

* sbt: `"software.amazon.api.models" % "dsql" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:dsql:1.0.5"`

#### ✅ ebs

* sbt: `"software.amazon.api.models" % "ebs" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ebs:1.0.2"`

#### ✅ efs

* sbt: `"software.amazon.api.models" % "efs" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:efs:1.0.3"`

#### ✅ eks

* sbt: `"software.amazon.api.models" % "eks" % "1.0.17"`
* mill: `ivy"software.amazon.api.models:eks:1.0.17"`

#### ✅ eks-auth

* sbt: `"software.amazon.api.models" % "eks-auth" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:eks-auth:1.0.1"`

#### ✅ elasticsearch-service

* sbt: `"software.amazon.api.models" % "elasticsearch-service" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:elasticsearch-service:1.0.5"`

#### ✅ elementalinference

* sbt: `"software.amazon.api.models" % "elementalinference" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:elementalinference:1.0.0"`

#### ✅ emr-containers

* sbt: `"software.amazon.api.models" % "emr-containers" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:emr-containers:1.0.3"`

#### ✅ emr-serverless

* sbt: `"software.amazon.api.models" % "emr-serverless" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:emr-serverless:1.0.9"`

#### ✅ entityresolution

* sbt: `"software.amazon.api.models" % "entityresolution" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:entityresolution:1.0.6"`

#### ✅ finspace

* sbt: `"software.amazon.api.models" % "finspace" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:finspace:1.0.2"`

#### ✅ finspace-data

* sbt: `"software.amazon.api.models" % "finspace-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:finspace-data:1.0.2"`

#### ✅ fis

* sbt: `"software.amazon.api.models" % "fis" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:fis:1.0.2"`

#### ✅ gameliftstreams

* sbt: `"software.amazon.api.models" % "gameliftstreams" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:gameliftstreams:1.0.10"`

#### ✅ geo-maps

* sbt: `"software.amazon.api.models" % "geo-maps" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:geo-maps:1.0.6"`

#### ✅ geo-places

* sbt: `"software.amazon.api.models" % "geo-places" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:geo-places:1.0.5"`

#### ✅ geo-routes

* sbt: `"software.amazon.api.models" % "geo-routes" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:geo-routes:1.0.3"`

#### ✅ glacier

* sbt: `"software.amazon.api.models" % "glacier" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:glacier:1.0.4"`

#### ✅ grafana

* sbt: `"software.amazon.api.models" % "grafana" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:grafana:1.0.3"`

#### ✅ greengrass

* sbt: `"software.amazon.api.models" % "greengrass" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:greengrass:1.0.2"`

#### ✅ greengrassv2

* sbt: `"software.amazon.api.models" % "greengrassv2" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:greengrassv2:1.0.2"`

#### ✅ groundstation

* sbt: `"software.amazon.api.models" % "groundstation" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:groundstation:1.0.5"`

#### ✅ guardduty

* sbt: `"software.amazon.api.models" % "guardduty" % "1.0.20"`
* mill: `ivy"software.amazon.api.models:guardduty:1.0.20"`

#### ✅ imagebuilder

* sbt: `"software.amazon.api.models" % "imagebuilder" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:imagebuilder:1.0.10"`

#### ✅ inspector-scan

* sbt: `"software.amazon.api.models" % "inspector-scan" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:inspector-scan:1.0.3"`

#### ✅ inspector2

* sbt: `"software.amazon.api.models" % "inspector2" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:inspector2:1.0.8"`

#### ✅ internetmonitor

* sbt: `"software.amazon.api.models" % "internetmonitor" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:internetmonitor:1.0.2"`

#### ✅ iot

* sbt: `"software.amazon.api.models" % "iot" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:iot:1.0.6"`

#### ✅ iot-data-plane

* sbt: `"software.amazon.api.models" % "iot-data-plane" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:iot-data-plane:1.0.3"`

#### ✅ iot-events

* sbt: `"software.amazon.api.models" % "iot-events" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iot-events:1.0.2"`

#### ✅ iot-events-data

* sbt: `"software.amazon.api.models" % "iot-events-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iot-events-data:1.0.2"`

#### ✅ iot-jobs-data-plane

* sbt: `"software.amazon.api.models" % "iot-jobs-data-plane" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iot-jobs-data-plane:1.0.2"`

#### ✅ iot-managed-integrations

* sbt: `"software.amazon.api.models" % "iot-managed-integrations" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:iot-managed-integrations:1.0.7"`

#### ✅ iot-wireless

* sbt: `"software.amazon.api.models" % "iot-wireless" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:iot-wireless:1.0.6"`

#### ✅ iotdeviceadvisor

* sbt: `"software.amazon.api.models" % "iotdeviceadvisor" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iotdeviceadvisor:1.0.2"`

#### ✅ iotsitewise

* sbt: `"software.amazon.api.models" % "iotsitewise" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:iotsitewise:1.0.5"`

#### ✅ iottwinmaker

* sbt: `"software.amazon.api.models" % "iottwinmaker" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iottwinmaker:1.0.2"`

#### ✅ ivs

* sbt: `"software.amazon.api.models" % "ivs" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:ivs:1.0.3"`

#### ✅ ivs-realtime

* sbt: `"software.amazon.api.models" % "ivs-realtime" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:ivs-realtime:1.0.7"`

#### ✅ ivschat

* sbt: `"software.amazon.api.models" % "ivschat" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ivschat:1.0.2"`

#### ✅ kafka

* sbt: `"software.amazon.api.models" % "kafka" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:kafka:1.0.8"`

#### ✅ kafkaconnect

* sbt: `"software.amazon.api.models" % "kafkaconnect" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:kafkaconnect:1.0.5"`

#### ✅ kinesis-video

* sbt: `"software.amazon.api.models" % "kinesis-video" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:kinesis-video:1.0.3"`

#### ✅ kinesis-video-archived-media

* sbt: `"software.amazon.api.models" % "kinesis-video-archived-media" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kinesis-video-archived-media:1.0.2"`

#### ✅ kinesis-video-media

* sbt: `"software.amazon.api.models" % "kinesis-video-media" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kinesis-video-media:1.0.2"`

#### ✅ kinesis-video-signaling

* sbt: `"software.amazon.api.models" % "kinesis-video-signaling" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kinesis-video-signaling:1.0.2"`

#### ✅ kinesis-video-webrtc-storage

* sbt: `"software.amazon.api.models" % "kinesis-video-webrtc-storage" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kinesis-video-webrtc-storage:1.0.2"`

#### ✅ lakeformation

* sbt: `"software.amazon.api.models" % "lakeformation" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:lakeformation:1.0.6"`

#### ✅ lambda

* sbt: `"software.amazon.api.models" % "lambda" % "1.0.17"`
* mill: `ivy"software.amazon.api.models:lambda:1.0.17"`

#### ✅ launch-wizard

* sbt: `"software.amazon.api.models" % "launch-wizard" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:launch-wizard:1.0.3"`

#### ✅ lex-model-building-service

* sbt: `"software.amazon.api.models" % "lex-model-building-service" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:lex-model-building-service:1.0.2"`

#### ✅ lex-models-v2

* sbt: `"software.amazon.api.models" % "lex-models-v2" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:lex-models-v2:1.0.7"`

#### ✅ lex-runtime-service

* sbt: `"software.amazon.api.models" % "lex-runtime-service" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:lex-runtime-service:1.0.2"`

#### ✅ lex-runtime-v2

* sbt: `"software.amazon.api.models" % "lex-runtime-v2" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:lex-runtime-v2:1.0.2"`

#### ✅ license-manager-linux-subscriptions

* sbt: `"software.amazon.api.models" % "license-manager-linux-subscriptions" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:license-manager-linux-subscriptions:1.0.2"`

#### ✅ license-manager-user-subscriptions

* sbt: `"software.amazon.api.models" % "license-manager-user-subscriptions" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:license-manager-user-subscriptions:1.0.4"`

#### ✅ location

* sbt: `"software.amazon.api.models" % "location" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:location:1.0.4"`

#### ✅ m2

* sbt: `"software.amazon.api.models" % "m2" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:m2:1.0.2"`

#### ✅ macie2

* sbt: `"software.amazon.api.models" % "macie2" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:macie2:1.0.3"`

#### ✅ managedblockchain

* sbt: `"software.amazon.api.models" % "managedblockchain" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:managedblockchain:1.0.2"`

#### ✅ managedblockchain-query

* sbt: `"software.amazon.api.models" % "managedblockchain-query" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:managedblockchain-query:1.0.2"`

#### ✅ marketplace-catalog

* sbt: `"software.amazon.api.models" % "marketplace-catalog" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:marketplace-catalog:1.0.6"`

#### ✅ marketplace-deployment

* sbt: `"software.amazon.api.models" % "marketplace-deployment" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:marketplace-deployment:1.0.2"`

#### ✅ marketplace-discovery

* sbt: `"software.amazon.api.models" % "marketplace-discovery" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:marketplace-discovery:1.0.0"`

#### ✅ marketplace-reporting

* sbt: `"software.amazon.api.models" % "marketplace-reporting" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:marketplace-reporting:1.0.2"`

#### ✅ mediaconnect

* sbt: `"software.amazon.api.models" % "mediaconnect" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:mediaconnect:1.0.7"`

#### ✅ mediaconvert

* sbt: `"software.amazon.api.models" % "mediaconvert" % "1.0.15"`
* mill: `ivy"software.amazon.api.models:mediaconvert:1.0.15"`

#### ✅ medialive

* sbt: `"software.amazon.api.models" % "medialive" % "1.0.18"`
* mill: `ivy"software.amazon.api.models:medialive:1.0.18"`

#### ✅ mediapackage

* sbt: `"software.amazon.api.models" % "mediapackage" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mediapackage:1.0.2"`

#### ✅ mediapackage-vod

* sbt: `"software.amazon.api.models" % "mediapackage-vod" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mediapackage-vod:1.0.2"`

#### ✅ mediapackagev2

* sbt: `"software.amazon.api.models" % "mediapackagev2" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:mediapackagev2:1.0.10"`

#### ✅ mediastore-data

* sbt: `"software.amazon.api.models" % "mediastore-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mediastore-data:1.0.2"`

#### ✅ mediatailor

* sbt: `"software.amazon.api.models" % "mediatailor" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:mediatailor:1.0.6"`

#### ✅ medical-imaging

* sbt: `"software.amazon.api.models" % "medical-imaging" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:medical-imaging:1.0.6"`

#### ✅ mgn

* sbt: `"software.amazon.api.models" % "mgn" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:mgn:1.0.5"`

#### ✅ migration-hub-refactor-spaces

* sbt: `"software.amazon.api.models" % "migration-hub-refactor-spaces" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:migration-hub-refactor-spaces:1.0.2"`

#### ✅ migrationhuborchestrator

* sbt: `"software.amazon.api.models" % "migrationhuborchestrator" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:migrationhuborchestrator:1.0.2"`

#### ✅ migrationhubstrategy

* sbt: `"software.amazon.api.models" % "migrationhubstrategy" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:migrationhubstrategy:1.0.2"`

#### ✅ mpa

* sbt: `"software.amazon.api.models" % "mpa" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:mpa:1.0.4"`

#### ✅ mq

* sbt: `"software.amazon.api.models" % "mq" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:mq:1.0.3"`

#### ✅ mwaa

* sbt: `"software.amazon.api.models" % "mwaa" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mwaa:1.0.2"`

#### ✅ neptune-graph

* sbt: `"software.amazon.api.models" % "neptune-graph" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:neptune-graph:1.0.3"`

#### ✅ neptunedata

* sbt: `"software.amazon.api.models" % "neptunedata" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:neptunedata:1.0.5"`

#### ✅ networkflowmonitor

* sbt: `"software.amazon.api.models" % "networkflowmonitor" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:networkflowmonitor:1.0.6"`

#### ✅ networkmanager

* sbt: `"software.amazon.api.models" % "networkmanager" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:networkmanager:1.0.4"`

#### ✅ networkmonitor

* sbt: `"software.amazon.api.models" % "networkmonitor" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:networkmonitor:1.0.2"`

#### ✅ notifications

* sbt: `"software.amazon.api.models" % "notifications" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:notifications:1.0.3"`

#### ✅ notificationscontacts

* sbt: `"software.amazon.api.models" % "notificationscontacts" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:notificationscontacts:1.0.2"`

#### ✅ nova-act

* sbt: `"software.amazon.api.models" % "nova-act" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:nova-act:1.0.0"`

#### ✅ oam

* sbt: `"software.amazon.api.models" % "oam" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:oam:1.0.2"`

#### ✅ observabilityadmin

* sbt: `"software.amazon.api.models" % "observabilityadmin" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:observabilityadmin:1.0.10"`

#### ✅ omics

* sbt: `"software.amazon.api.models" % "omics" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:omics:1.0.7"`

#### ✅ opensearch

* sbt: `"software.amazon.api.models" % "opensearch" % "1.0.18"`
* mill: `ivy"software.amazon.api.models:opensearch:1.0.18"`

#### ✅ osis

* sbt: `"software.amazon.api.models" % "osis" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:osis:1.0.5"`

#### ✅ outposts

* sbt: `"software.amazon.api.models" % "outposts" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:outposts:1.0.7"`

#### ✅ panorama

* sbt: `"software.amazon.api.models" % "panorama" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:panorama:1.0.2"`

#### ✅ payment-cryptography-data

* sbt: `"software.amazon.api.models" % "payment-cryptography-data" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:payment-cryptography-data:1.0.6"`

#### ✅ pca-connector-ad

* sbt: `"software.amazon.api.models" % "pca-connector-ad" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pca-connector-ad:1.0.2"`

#### ✅ pca-connector-scep

* sbt: `"software.amazon.api.models" % "pca-connector-scep" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:pca-connector-scep:1.0.3"`

#### ✅ personalize-events

* sbt: `"software.amazon.api.models" % "personalize-events" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:personalize-events:1.0.2"`

#### ✅ personalize-runtime

* sbt: `"software.amazon.api.models" % "personalize-runtime" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:personalize-runtime:1.0.2"`

#### ✅ pinpoint

* sbt: `"software.amazon.api.models" % "pinpoint" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pinpoint:1.0.2"`

#### ✅ pinpoint-email

* sbt: `"software.amazon.api.models" % "pinpoint-email" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pinpoint-email:1.0.2"`

#### ✅ pinpoint-sms-voice

* sbt: `"software.amazon.api.models" % "pinpoint-sms-voice" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pinpoint-sms-voice:1.0.2"`

#### ✅ pipes

* sbt: `"software.amazon.api.models" % "pipes" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pipes:1.0.2"`

#### ✅ polly

* sbt: `"software.amazon.api.models" % "polly" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:polly:1.0.6"`

#### ✅ qapps

* sbt: `"software.amazon.api.models" % "qapps" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:qapps:1.0.3"`

#### ✅ qbusiness

* sbt: `"software.amazon.api.models" % "qbusiness" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:qbusiness:1.0.6"`

#### ✅ qconnect

* sbt: `"software.amazon.api.models" % "qconnect" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:qconnect:1.0.9"`

#### ✅ quicksight

* sbt: `"software.amazon.api.models" % "quicksight" % "1.0.21"`
* mill: `ivy"software.amazon.api.models:quicksight:1.0.21"`

#### ✅ ram

* sbt: `"software.amazon.api.models" % "ram" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:ram:1.0.4"`

#### ✅ rbin

* sbt: `"software.amazon.api.models" % "rbin" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:rbin:1.0.3"`

#### ✅ rds-data

* sbt: `"software.amazon.api.models" % "rds-data" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:rds-data:1.0.2"`

#### ✅ repostspace

* sbt: `"software.amazon.api.models" % "repostspace" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:repostspace:1.0.3"`

#### ✅ resiliencehub

* sbt: `"software.amazon.api.models" % "resiliencehub" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:resiliencehub:1.0.2"`

#### ✅ resource-explorer-2

* sbt: `"software.amazon.api.models" % "resource-explorer-2" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:resource-explorer-2:1.0.3"`

#### ✅ resource-groups

* sbt: `"software.amazon.api.models" % "resource-groups" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:resource-groups:1.0.2"`

#### ✅ rolesanywhere

* sbt: `"software.amazon.api.models" % "rolesanywhere" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:rolesanywhere:1.0.3"`

#### ✅ route53-recovery-control-config

* sbt: `"software.amazon.api.models" % "route53-recovery-control-config" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:route53-recovery-control-config:1.0.2"`

#### ✅ route53-recovery-readiness

* sbt: `"software.amazon.api.models" % "route53-recovery-readiness" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:route53-recovery-readiness:1.0.2"`

#### ✅ route53globalresolver

* sbt: `"software.amazon.api.models" % "route53globalresolver" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:route53globalresolver:1.0.1"`

#### ✅ route53profiles

* sbt: `"software.amazon.api.models" % "route53profiles" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:route53profiles:1.0.2"`

#### ✅ rtbfabric

* sbt: `"software.amazon.api.models" % "rtbfabric" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:rtbfabric:1.0.5"`

#### ✅ rum

* sbt: `"software.amazon.api.models" % "rum" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:rum:1.0.3"`

#### ✅ s3files

* sbt: `"software.amazon.api.models" % "s3files" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:s3files:1.0.0"`

#### ✅ s3outposts

* sbt: `"software.amazon.api.models" % "s3outposts" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:s3outposts:1.0.2"`

#### ✅ s3tables

* sbt: `"software.amazon.api.models" % "s3tables" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:s3tables:1.0.10"`

#### ✅ s3vectors

* sbt: `"software.amazon.api.models" % "s3vectors" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:s3vectors:1.0.4"`

#### ✅ sagemaker-a2i-runtime

* sbt: `"software.amazon.api.models" % "sagemaker-a2i-runtime" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sagemaker-a2i-runtime:1.0.2"`

#### ✅ sagemaker-edge

* sbt: `"software.amazon.api.models" % "sagemaker-edge" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sagemaker-edge:1.0.2"`

#### ✅ sagemaker-featurestore-runtime

* sbt: `"software.amazon.api.models" % "sagemaker-featurestore-runtime" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sagemaker-featurestore-runtime:1.0.2"`

#### ✅ sagemaker-geospatial

* sbt: `"software.amazon.api.models" % "sagemaker-geospatial" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sagemaker-geospatial:1.0.2"`

#### ✅ sagemaker-metrics

* sbt: `"software.amazon.api.models" % "sagemaker-metrics" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sagemaker-metrics:1.0.2"`

#### ✅ sagemaker-runtime

* sbt: `"software.amazon.api.models" % "sagemaker-runtime" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:sagemaker-runtime:1.0.3"`

#### ✅ sagemaker-runtime-http2

* sbt: `"software.amazon.api.models" % "sagemaker-runtime-http2" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:sagemaker-runtime-http2:1.0.0"`

#### ✅ savingsplans

* sbt: `"software.amazon.api.models" % "savingsplans" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:savingsplans:1.0.5"`

#### ✅ scheduler

* sbt: `"software.amazon.api.models" % "scheduler" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:scheduler:1.0.2"`

#### ✅ schemas

* sbt: `"software.amazon.api.models" % "schemas" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:schemas:1.0.2"`

#### ✅ security-ir

* sbt: `"software.amazon.api.models" % "security-ir" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:security-ir:1.0.5"`

#### ✅ securityagent

* sbt: `"software.amazon.api.models" % "securityagent" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:securityagent:1.0.0"`

#### ✅ securityhub

* sbt: `"software.amazon.api.models" % "securityhub" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:securityhub:1.0.9"`

#### ✅ securitylake

* sbt: `"software.amazon.api.models" % "securitylake" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:securitylake:1.0.2"`

#### ✅ serverlessapplicationrepository

* sbt: `"software.amazon.api.models" % "serverlessapplicationrepository" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:serverlessapplicationrepository:1.0.2"`

#### ✅ service-catalog-appregistry

* sbt: `"software.amazon.api.models" % "service-catalog-appregistry" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:service-catalog-appregistry:1.0.2"`

#### ✅ sesv2

* sbt: `"software.amazon.api.models" % "sesv2" % "1.0.12"`
* mill: `ivy"software.amazon.api.models:sesv2:1.0.12"`

#### ✅ signer

* sbt: `"software.amazon.api.models" % "signer" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:signer:1.0.3"`

#### ✅ signer-data

* sbt: `"software.amazon.api.models" % "signer-data" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:signer-data:1.0.0"`

#### ✅ signin

* sbt: `"software.amazon.api.models" % "signin" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:signin:1.0.0"`

#### ✅ simpledbv2

* sbt: `"software.amazon.api.models" % "simpledbv2" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:simpledbv2:1.0.0"`

#### ✅ simspaceweaver

* sbt: `"software.amazon.api.models" % "simspaceweaver" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:simspaceweaver:1.0.2"`

#### ✅ snow-device-management

* sbt: `"software.amazon.api.models" % "snow-device-management" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:snow-device-management:1.0.2"`

#### ✅ socialmessaging

* sbt: `"software.amazon.api.models" % "socialmessaging" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:socialmessaging:1.0.4"`

#### ✅ ssm-guiconnect

* sbt: `"software.amazon.api.models" % "ssm-guiconnect" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ssm-guiconnect:1.0.2"`

#### ✅ ssm-incidents

* sbt: `"software.amazon.api.models" % "ssm-incidents" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ssm-incidents:1.0.2"`

#### ✅ ssm-quicksetup

* sbt: `"software.amazon.api.models" % "ssm-quicksetup" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ssm-quicksetup:1.0.2"`

#### ✅ ssm-sap

* sbt: `"software.amazon.api.models" % "ssm-sap" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:ssm-sap:1.0.4"`

#### ✅ sso

* sbt: `"software.amazon.api.models" % "sso" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:sso:1.0.2"`

#### ✅ sso-oidc

* sbt: `"software.amazon.api.models" % "sso-oidc" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:sso-oidc:1.0.3"`

#### ✅ supplychain

* sbt: `"software.amazon.api.models" % "supplychain" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:supplychain:1.0.2"`

#### ✅ support-app

* sbt: `"software.amazon.api.models" % "support-app" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:support-app:1.0.2"`

#### ✅ sustainability

* sbt: `"software.amazon.api.models" % "sustainability" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:sustainability:1.0.0"`

#### ✅ synthetics

* sbt: `"software.amazon.api.models" % "synthetics" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:synthetics:1.0.5"`

#### ✅ taxsettings

* sbt: `"software.amazon.api.models" % "taxsettings" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:taxsettings:1.0.2"`

#### ✅ tnb

* sbt: `"software.amazon.api.models" % "tnb" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:tnb:1.0.2"`

#### ✅ transcribe-streaming

* sbt: `"software.amazon.api.models" % "transcribe-streaming" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:transcribe-streaming:1.0.7"`

#### ✅ trustedadvisor

* sbt: `"software.amazon.api.models" % "trustedadvisor" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:trustedadvisor:1.0.3"`

#### ✅ uxc

* sbt: `"software.amazon.api.models" % "uxc" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:uxc:1.0.0"`

#### ✅ vpc-lattice

* sbt: `"software.amazon.api.models" % "vpc-lattice" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:vpc-lattice:1.0.4"`

#### ✅ wellarchitected

* sbt: `"software.amazon.api.models" % "wellarchitected" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:wellarchitected:1.0.2"`

#### ✅ wickr

* sbt: `"software.amazon.api.models" % "wickr" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:wickr:1.0.1"`

#### ✅ wisdom

* sbt: `"software.amazon.api.models" % "wisdom" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:wisdom:1.0.2"`

#### ✅ workdocs

* sbt: `"software.amazon.api.models" % "workdocs" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:workdocs:1.0.2"`

#### ✅ workmailmessageflow

* sbt: `"software.amazon.api.models" % "workmailmessageflow" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:workmailmessageflow:1.0.2"`

#### ✅ workspaces-thin-client

* sbt: `"software.amazon.api.models" % "workspaces-thin-client" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:workspaces-thin-client:1.0.5"`

#### ✅ workspaces-web

* sbt: `"software.amazon.api.models" % "workspaces-web" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:workspaces-web:1.0.8"`

#### ✅ xray

* sbt: `"software.amazon.api.models" % "xray" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:xray:1.0.3"`

### ec2Query


#### ✅ ec2

* sbt: `"software.amazon.api.models" % "ec2" % "1.0.78"`
* mill: `ivy"software.amazon.api.models:ec2:1.0.78"`

### awsQuery


#### ✅ auto-scaling

* sbt: `"software.amazon.api.models" % "auto-scaling" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:auto-scaling:1.0.10"`

#### ✅ cloudformation

* sbt: `"software.amazon.api.models" % "cloudformation" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:cloudformation:1.0.9"`

#### ✅ cloudsearch

* sbt: `"software.amazon.api.models" % "cloudsearch" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudsearch:1.0.2"`

#### ✅ docdb

* sbt: `"software.amazon.api.models" % "docdb" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:docdb:1.0.5"`

#### ✅ elastic-beanstalk

* sbt: `"software.amazon.api.models" % "elastic-beanstalk" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:elastic-beanstalk:1.0.3"`

#### ✅ elastic-load-balancing

* sbt: `"software.amazon.api.models" % "elastic-load-balancing" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:elastic-load-balancing:1.0.2"`

#### ✅ elastic-load-balancing-v2

* sbt: `"software.amazon.api.models" % "elastic-load-balancing-v2" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:elastic-load-balancing-v2:1.0.8"`

#### ✅ elasticache

* sbt: `"software.amazon.api.models" % "elasticache" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:elasticache:1.0.3"`

#### ✅ iam

* sbt: `"software.amazon.api.models" % "iam" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:iam:1.0.9"`

#### ✅ neptune

* sbt: `"software.amazon.api.models" % "neptune" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:neptune:1.0.6"`

#### ✅ rds

* sbt: `"software.amazon.api.models" % "rds" % "1.0.24"`
* mill: `ivy"software.amazon.api.models:rds:1.0.24"`

#### ✅ redshift

* sbt: `"software.amazon.api.models" % "redshift" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:redshift:1.0.7"`

#### ✅ ses

* sbt: `"software.amazon.api.models" % "ses" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ses:1.0.2"`

#### ✅ sns

* sbt: `"software.amazon.api.models" % "sns" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:sns:1.0.3"`

#### ✅ sts

* sbt: `"software.amazon.api.models" % "sts" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:sts:1.0.6"`

### awsJson1_0


#### ✅ apprunner

* sbt: `"software.amazon.api.models" % "apprunner" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:apprunner:1.0.3"`

#### ✅ arc-region-switch

* sbt: `"software.amazon.api.models" % "arc-region-switch" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:arc-region-switch:1.0.6"`

#### ✅ b2bi

* sbt: `"software.amazon.api.models" % "b2bi" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:b2bi:1.0.4"`

#### ✅ backup-gateway

* sbt: `"software.amazon.api.models" % "backup-gateway" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:backup-gateway:1.0.3"`

#### ✅ bcm-dashboards

* sbt: `"software.amazon.api.models" % "bcm-dashboards" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:bcm-dashboards:1.0.3"`

#### ✅ bcm-pricing-calculator

* sbt: `"software.amazon.api.models" % "bcm-pricing-calculator" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:bcm-pricing-calculator:1.0.4"`

#### ✅ bcm-recommended-actions

* sbt: `"software.amazon.api.models" % "bcm-recommended-actions" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:bcm-recommended-actions:1.0.2"`

#### ✅ billing

* sbt: `"software.amazon.api.models" % "billing" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:billing:1.0.6"`

#### ✅ cloudcontrol

* sbt: `"software.amazon.api.models" % "cloudcontrol" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudcontrol:1.0.2"`

#### ✅ cloudwatch

* sbt: `"software.amazon.api.models" % "cloudwatch" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:cloudwatch:1.0.9"`

#### ✅ codeconnections

* sbt: `"software.amazon.api.models" % "codeconnections" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:codeconnections:1.0.3"`

#### ✅ codestar-connections

* sbt: `"software.amazon.api.models" % "codestar-connections" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codestar-connections:1.0.2"`

#### ✅ compute-optimizer

* sbt: `"software.amazon.api.models" % "compute-optimizer" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:compute-optimizer:1.0.5"`

#### ✅ compute-optimizer-automation

* sbt: `"software.amazon.api.models" % "compute-optimizer-automation" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:compute-optimizer-automation:1.0.1"`

#### ✅ cost-optimization-hub

* sbt: `"software.amazon.api.models" % "cost-optimization-hub" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:cost-optimization-hub:1.0.5"`

#### ✅ dynamodb

* sbt: `"software.amazon.api.models" % "dynamodb" % "1.0.11"`
* mill: `ivy"software.amazon.api.models:dynamodb:1.0.11"`

#### ✅ dynamodb-streams

* sbt: `"software.amazon.api.models" % "dynamodb-streams" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:dynamodb-streams:1.0.4"`

#### ✅ evs

* sbt: `"software.amazon.api.models" % "evs" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:evs:1.0.8"`

#### ✅ freetier

* sbt: `"software.amazon.api.models" % "freetier" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:freetier:1.0.2"`

#### ✅ healthlake

* sbt: `"software.amazon.api.models" % "healthlake" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:healthlake:1.0.3"`

#### ✅ interconnect

* sbt: `"software.amazon.api.models" % "interconnect" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:interconnect:1.0.0"`

#### ✅ invoicing

* sbt: `"software.amazon.api.models" % "invoicing" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:invoicing:1.0.6"`

#### ✅ iotfleetwise

* sbt: `"software.amazon.api.models" % "iotfleetwise" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:iotfleetwise:1.0.3"`

#### ✅ kendra-ranking

* sbt: `"software.amazon.api.models" % "kendra-ranking" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:kendra-ranking:1.0.1"`

#### ✅ keyspaces

* sbt: `"software.amazon.api.models" % "keyspaces" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:keyspaces:1.0.4"`

#### ✅ keyspacesstreams

* sbt: `"software.amazon.api.models" % "keyspacesstreams" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:keyspacesstreams:1.0.4"`

#### ✅ lookoutequipment

* sbt: `"software.amazon.api.models" % "lookoutequipment" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:lookoutequipment:1.0.2"`

#### ✅ mailmanager

* sbt: `"software.amazon.api.models" % "mailmanager" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:mailmanager:1.0.5"`

#### ✅ marketplace-agreement

* sbt: `"software.amazon.api.models" % "marketplace-agreement" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:marketplace-agreement:1.0.5"`

#### ✅ mwaa-serverless

* sbt: `"software.amazon.api.models" % "mwaa-serverless" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:mwaa-serverless:1.0.0"`

#### ✅ network-firewall

* sbt: `"software.amazon.api.models" % "network-firewall" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:network-firewall:1.0.10"`

#### ✅ odb

* sbt: `"software.amazon.api.models" % "odb" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:odb:1.0.8"`

#### ✅ opensearchserverless

* sbt: `"software.amazon.api.models" % "opensearchserverless" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:opensearchserverless:1.0.8"`

#### ✅ partnercentral-account

* sbt: `"software.amazon.api.models" % "partnercentral-account" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:partnercentral-account:1.0.2"`

#### ✅ partnercentral-benefits

* sbt: `"software.amazon.api.models" % "partnercentral-benefits" % "1.0.0"`
* mill: `ivy"software.amazon.api.models:partnercentral-benefits:1.0.0"`

#### ✅ partnercentral-channel

* sbt: `"software.amazon.api.models" % "partnercentral-channel" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:partnercentral-channel:1.0.1"`

#### ✅ partnercentral-selling

* sbt: `"software.amazon.api.models" % "partnercentral-selling" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:partnercentral-selling:1.0.9"`

#### ✅ payment-cryptography

* sbt: `"software.amazon.api.models" % "payment-cryptography" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:payment-cryptography:1.0.8"`

#### ✅ pcs

* sbt: `"software.amazon.api.models" % "pcs" % "1.0.15"`
* mill: `ivy"software.amazon.api.models:pcs:1.0.15"`

#### ✅ pinpoint-sms-voice-v2

* sbt: `"software.amazon.api.models" % "pinpoint-sms-voice-v2" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:pinpoint-sms-voice-v2:1.0.6"`

#### ✅ proton

* sbt: `"software.amazon.api.models" % "proton" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:proton:1.0.2"`

#### ✅ route53-recovery-cluster

* sbt: `"software.amazon.api.models" % "route53-recovery-cluster" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:route53-recovery-cluster:1.0.2"`

#### ✅ sfn

* sbt: `"software.amazon.api.models" % "sfn" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:sfn:1.0.5"`

#### ✅ sqs

* sbt: `"software.amazon.api.models" % "sqs" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:sqs:1.0.5"`

#### ✅ swf

* sbt: `"software.amazon.api.models" % "swf" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:swf:1.0.2"`

#### ✅ timestream-influxdb

* sbt: `"software.amazon.api.models" % "timestream-influxdb" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:timestream-influxdb:1.0.6"`

#### ✅ timestream-query

* sbt: `"software.amazon.api.models" % "timestream-query" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:timestream-query:1.0.2"`

#### ✅ timestream-write

* sbt: `"software.amazon.api.models" % "timestream-write" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:timestream-write:1.0.2"`

#### ✅ verifiedpermissions

* sbt: `"software.amazon.api.models" % "verifiedpermissions" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:verifiedpermissions:1.0.7"`

#### ✅ voice-id

* sbt: `"software.amazon.api.models" % "voice-id" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:voice-id:1.0.2"`

#### ✅ workspaces-instances

* sbt: `"software.amazon.api.models" % "workspaces-instances" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:workspaces-instances:1.0.3"`

### awsJson1_1


#### ✅ acm

* sbt: `"software.amazon.api.models" % "acm" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:acm:1.0.4"`

#### ✅ acm-pca

* sbt: `"software.amazon.api.models" % "acm-pca" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:acm-pca:1.0.4"`

#### ✅ application-auto-scaling

* sbt: `"software.amazon.api.models" % "application-auto-scaling" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:application-auto-scaling:1.0.2"`

#### ✅ application-discovery-service

* sbt: `"software.amazon.api.models" % "application-discovery-service" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:application-discovery-service:1.0.2"`

#### ✅ application-insights

* sbt: `"software.amazon.api.models" % "application-insights" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:application-insights:1.0.2"`

#### ✅ appstream

* sbt: `"software.amazon.api.models" % "appstream" % "1.0.11"`
* mill: `ivy"software.amazon.api.models:appstream:1.0.11"`

#### ✅ athena

* sbt: `"software.amazon.api.models" % "athena" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:athena:1.0.5"`

#### ✅ auto-scaling-plans

* sbt: `"software.amazon.api.models" % "auto-scaling-plans" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:auto-scaling-plans:1.0.2"`

#### ✅ bcm-data-exports

* sbt: `"software.amazon.api.models" % "bcm-data-exports" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:bcm-data-exports:1.0.3"`

#### ✅ bedrock-data-automation-runtime

* sbt: `"software.amazon.api.models" % "bedrock-data-automation-runtime" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:bedrock-data-automation-runtime:1.0.5"`

#### ✅ budgets

* sbt: `"software.amazon.api.models" % "budgets" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:budgets:1.0.9"`

#### ✅ cloud9

* sbt: `"software.amazon.api.models" % "cloud9" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloud9:1.0.2"`

#### ✅ cloudhsm

* sbt: `"software.amazon.api.models" % "cloudhsm" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudhsm:1.0.2"`

#### ✅ cloudhsm-v2

* sbt: `"software.amazon.api.models" % "cloudhsm-v2" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudhsm-v2:1.0.2"`

#### ✅ cloudtrail

* sbt: `"software.amazon.api.models" % "cloudtrail" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:cloudtrail:1.0.4"`

#### ✅ cloudwatch-events

* sbt: `"software.amazon.api.models" % "cloudwatch-events" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cloudwatch-events:1.0.2"`

#### ✅ cloudwatch-logs

* sbt: `"software.amazon.api.models" % "cloudwatch-logs" % "1.0.19"`
* mill: `ivy"software.amazon.api.models:cloudwatch-logs:1.0.19"`

#### ✅ codebuild

* sbt: `"software.amazon.api.models" % "codebuild" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:codebuild:1.0.4"`

#### ✅ codecommit

* sbt: `"software.amazon.api.models" % "codecommit" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codecommit:1.0.2"`

#### ✅ codedeploy

* sbt: `"software.amazon.api.models" % "codedeploy" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codedeploy:1.0.2"`

#### ✅ codepipeline

* sbt: `"software.amazon.api.models" % "codepipeline" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:codepipeline:1.0.2"`

#### ✅ cognito-identity

* sbt: `"software.amazon.api.models" % "cognito-identity" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cognito-identity:1.0.2"`

#### ✅ cognito-identity-provider

* sbt: `"software.amazon.api.models" % "cognito-identity-provider" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:cognito-identity-provider:1.0.7"`

#### ✅ comprehend

* sbt: `"software.amazon.api.models" % "comprehend" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:comprehend:1.0.2"`

#### ✅ comprehendmedical

* sbt: `"software.amazon.api.models" % "comprehendmedical" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:comprehendmedical:1.0.3"`

#### ✅ config-service

* sbt: `"software.amazon.api.models" % "config-service" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:config-service:1.0.9"`

#### ✅ cost-and-usage-report-service

* sbt: `"software.amazon.api.models" % "cost-and-usage-report-service" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:cost-and-usage-report-service:1.0.2"`

#### ✅ cost-explorer

* sbt: `"software.amazon.api.models" % "cost-explorer" % "1.0.11"`
* mill: `ivy"software.amazon.api.models:cost-explorer:1.0.11"`

#### ✅ data-pipeline

* sbt: `"software.amazon.api.models" % "data-pipeline" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:data-pipeline:1.0.2"`

#### ✅ database-migration-service

* sbt: `"software.amazon.api.models" % "database-migration-service" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:database-migration-service:1.0.9"`

#### ✅ datasync

* sbt: `"software.amazon.api.models" % "datasync" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:datasync:1.0.8"`

#### ✅ dax

* sbt: `"software.amazon.api.models" % "dax" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:dax:1.0.3"`

#### ✅ device-farm

* sbt: `"software.amazon.api.models" % "device-farm" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:device-farm:1.0.4"`

#### ✅ direct-connect

* sbt: `"software.amazon.api.models" % "direct-connect" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:direct-connect:1.0.4"`

#### ✅ directory-service

* sbt: `"software.amazon.api.models" % "directory-service" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:directory-service:1.0.5"`

#### ✅ ec2-instance-connect

* sbt: `"software.amazon.api.models" % "ec2-instance-connect" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ec2-instance-connect:1.0.2"`

#### ✅ ecr

* sbt: `"software.amazon.api.models" % "ecr" % "1.0.13"`
* mill: `ivy"software.amazon.api.models:ecr:1.0.13"`

#### ✅ ecr-public

* sbt: `"software.amazon.api.models" % "ecr-public" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ecr-public:1.0.2"`

#### ✅ ecs

* sbt: `"software.amazon.api.models" % "ecs" % "1.0.27"`
* mill: `ivy"software.amazon.api.models:ecs:1.0.27"`

#### ✅ emr

* sbt: `"software.amazon.api.models" % "emr" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:emr:1.0.8"`

#### ✅ eventbridge

* sbt: `"software.amazon.api.models" % "eventbridge" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:eventbridge:1.0.4"`

#### ✅ firehose

* sbt: `"software.amazon.api.models" % "firehose" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:firehose:1.0.2"`

#### ✅ fms

* sbt: `"software.amazon.api.models" % "fms" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:fms:1.0.2"`

#### ✅ forecast

* sbt: `"software.amazon.api.models" % "forecast" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:forecast:1.0.2"`

#### ✅ forecastquery

* sbt: `"software.amazon.api.models" % "forecastquery" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:forecastquery:1.0.2"`

#### ✅ frauddetector

* sbt: `"software.amazon.api.models" % "frauddetector" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:frauddetector:1.0.2"`

#### ✅ fsx

* sbt: `"software.amazon.api.models" % "fsx" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:fsx:1.0.9"`

#### ✅ gamelift

* sbt: `"software.amazon.api.models" % "gamelift" % "1.0.11"`
* mill: `ivy"software.amazon.api.models:gamelift:1.0.11"`

#### ✅ global-accelerator

* sbt: `"software.amazon.api.models" % "global-accelerator" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:global-accelerator:1.0.2"`

#### ✅ glue

* sbt: `"software.amazon.api.models" % "glue" % "1.0.24"`
* mill: `ivy"software.amazon.api.models:glue:1.0.24"`

#### ✅ health

* sbt: `"software.amazon.api.models" % "health" % "1.0.6"`
* mill: `ivy"software.amazon.api.models:health:1.0.6"`

#### ✅ identitystore

* sbt: `"software.amazon.api.models" % "identitystore" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:identitystore:1.0.5"`

#### ✅ inspector

* sbt: `"software.amazon.api.models" % "inspector" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:inspector:1.0.2"`

#### ✅ iotsecuretunneling

* sbt: `"software.amazon.api.models" % "iotsecuretunneling" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iotsecuretunneling:1.0.2"`

#### ✅ iotthingsgraph

* sbt: `"software.amazon.api.models" % "iotthingsgraph" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:iotthingsgraph:1.0.2"`

#### ✅ kendra

* sbt: `"software.amazon.api.models" % "kendra" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kendra:1.0.2"`

#### ✅ kinesis

* sbt: `"software.amazon.api.models" % "kinesis" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:kinesis:1.0.7"`

#### ✅ kinesis-analytics

* sbt: `"software.amazon.api.models" % "kinesis-analytics" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:kinesis-analytics:1.0.2"`

#### ✅ kinesis-analytics-v2

* sbt: `"software.amazon.api.models" % "kinesis-analytics-v2" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:kinesis-analytics-v2:1.0.3"`

#### ✅ kms

* sbt: `"software.amazon.api.models" % "kms" % "1.0.12"`
* mill: `ivy"software.amazon.api.models:kms:1.0.12"`

#### ✅ license-manager

* sbt: `"software.amazon.api.models" % "license-manager" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:license-manager:1.0.4"`

#### ✅ lightsail

* sbt: `"software.amazon.api.models" % "lightsail" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:lightsail:1.0.7"`

#### ✅ machine-learning

* sbt: `"software.amazon.api.models" % "machine-learning" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:machine-learning:1.0.2"`

#### ✅ marketplace-commerce-analytics

* sbt: `"software.amazon.api.models" % "marketplace-commerce-analytics" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:marketplace-commerce-analytics:1.0.2"`

#### ✅ marketplace-entitlement-service

* sbt: `"software.amazon.api.models" % "marketplace-entitlement-service" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:marketplace-entitlement-service:1.0.5"`

#### ✅ marketplace-metering

* sbt: `"software.amazon.api.models" % "marketplace-metering" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:marketplace-metering:1.0.5"`

#### ✅ mediastore

* sbt: `"software.amazon.api.models" % "mediastore" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mediastore:1.0.2"`

#### ✅ memorydb

* sbt: `"software.amazon.api.models" % "memorydb" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:memorydb:1.0.3"`

#### ✅ migration-hub

* sbt: `"software.amazon.api.models" % "migration-hub" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:migration-hub:1.0.2"`

#### ✅ migrationhub-config

* sbt: `"software.amazon.api.models" % "migrationhub-config" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:migrationhub-config:1.0.2"`

#### ✅ mturk

* sbt: `"software.amazon.api.models" % "mturk" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:mturk:1.0.2"`

#### ✅ organizations

* sbt: `"software.amazon.api.models" % "organizations" % "1.0.13"`
* mill: `ivy"software.amazon.api.models:organizations:1.0.13"`

#### ✅ personalize

* sbt: `"software.amazon.api.models" % "personalize" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:personalize:1.0.3"`

#### ✅ pi

* sbt: `"software.amazon.api.models" % "pi" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:pi:1.0.2"`

#### ✅ pricing

* sbt: `"software.amazon.api.models" % "pricing" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:pricing:1.0.4"`

#### ✅ redshift-data

* sbt: `"software.amazon.api.models" % "redshift-data" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:redshift-data:1.0.4"`

#### ✅ redshift-serverless

* sbt: `"software.amazon.api.models" % "redshift-serverless" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:redshift-serverless:1.0.5"`

#### ✅ rekognition

* sbt: `"software.amazon.api.models" % "rekognition" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:rekognition:1.0.3"`

#### ✅ resource-groups-tagging-api

* sbt: `"software.amazon.api.models" % "resource-groups-tagging-api" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:resource-groups-tagging-api:1.0.3"`

#### ✅ route-53-domains

* sbt: `"software.amazon.api.models" % "route-53-domains" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:route-53-domains:1.0.3"`

#### ✅ route53resolver

* sbt: `"software.amazon.api.models" % "route53resolver" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:route53resolver:1.0.5"`

#### ✅ sagemaker

* sbt: `"software.amazon.api.models" % "sagemaker" % "1.0.48"`
* mill: `ivy"software.amazon.api.models:sagemaker:1.0.48"`

#### ✅ secrets-manager

* sbt: `"software.amazon.api.models" % "secrets-manager" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:secrets-manager:1.0.4"`

#### ✅ service-catalog

* sbt: `"software.amazon.api.models" % "service-catalog" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:service-catalog:1.0.2"`

#### ✅ service-quotas

* sbt: `"software.amazon.api.models" % "service-quotas" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:service-quotas:1.0.3"`

#### ✅ servicediscovery

* sbt: `"software.amazon.api.models" % "servicediscovery" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:servicediscovery:1.0.3"`

#### ✅ shield

* sbt: `"software.amazon.api.models" % "shield" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:shield:1.0.2"`

#### ✅ snowball

* sbt: `"software.amazon.api.models" % "snowball" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:snowball:1.0.3"`

#### ✅ ssm

* sbt: `"software.amazon.api.models" % "ssm" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:ssm:1.0.7"`

#### ✅ ssm-contacts

* sbt: `"software.amazon.api.models" % "ssm-contacts" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:ssm-contacts:1.0.2"`

#### ✅ sso-admin

* sbt: `"software.amazon.api.models" % "sso-admin" % "1.0.5"`
* mill: `ivy"software.amazon.api.models:sso-admin:1.0.5"`

#### ✅ storage-gateway

* sbt: `"software.amazon.api.models" % "storage-gateway" % "1.0.4"`
* mill: `ivy"software.amazon.api.models:storage-gateway:1.0.4"`

#### ✅ support

* sbt: `"software.amazon.api.models" % "support" % "1.0.1"`
* mill: `ivy"software.amazon.api.models:support:1.0.1"`

#### ✅ textract

* sbt: `"software.amazon.api.models" % "textract" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:textract:1.0.3"`

#### ✅ transcribe

* sbt: `"software.amazon.api.models" % "transcribe" % "1.0.7"`
* mill: `ivy"software.amazon.api.models:transcribe:1.0.7"`

#### ✅ transfer

* sbt: `"software.amazon.api.models" % "transfer" % "1.0.9"`
* mill: `ivy"software.amazon.api.models:transfer:1.0.9"`

#### ✅ translate

* sbt: `"software.amazon.api.models" % "translate" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:translate:1.0.2"`

#### ✅ waf

* sbt: `"software.amazon.api.models" % "waf" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:waf:1.0.2"`

#### ✅ waf-regional

* sbt: `"software.amazon.api.models" % "waf-regional" % "1.0.2"`
* mill: `ivy"software.amazon.api.models:waf-regional:1.0.2"`

#### ✅ wafv2

* sbt: `"software.amazon.api.models" % "wafv2" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:wafv2:1.0.8"`

#### ✅ workmail

* sbt: `"software.amazon.api.models" % "workmail" % "1.0.3"`
* mill: `ivy"software.amazon.api.models:workmail:1.0.3"`

#### ✅ workspaces

* sbt: `"software.amazon.api.models" % "workspaces" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:workspaces:1.0.8"`

### restXml


#### ✅ cloudfront

* sbt: `"software.amazon.api.models" % "cloudfront" % "1.0.14"`
* mill: `ivy"software.amazon.api.models:cloudfront:1.0.14"`

#### ✅ route-53

* sbt: `"software.amazon.api.models" % "route-53" % "1.0.8"`
* mill: `ivy"software.amazon.api.models:route-53:1.0.8"`

#### ✅ s3

* sbt: `"software.amazon.api.models" % "s3" % "1.0.17"`
* mill: `ivy"software.amazon.api.models:s3:1.0.17"`

#### ✅ s3-control

* sbt: `"software.amazon.api.models" % "s3-control" % "1.0.10"`
* mill: `ivy"software.amazon.api.models:s3-control:1.0.10"`
