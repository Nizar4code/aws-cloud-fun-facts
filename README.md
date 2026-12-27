# AWS Cloud Fun Facts

[![English](https://img.shields.io/badge/lang-EN-blue)](README.md) [![Bahasa Indonesia](https://img.shields.io/badge/lang-ID-red)](README.id.md)

A serverless web app that shows a random cloud fact. The backend runs on AWS (API Gateway, Lambda, DynamoDB), while the web page is hosted on GitHub Pages and deployed automatically with GitHub Actions.

**Demo:** https://nizar4code.github.io/aws-cloud-fun-facts/

## Architecture

![AWS Cloud Fun Facts architecture diagram](docs/architecture.png)

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (`fetch`), hosted on GitHub Pages |
| API | Amazon API Gateway (HTTP API), route `GET /fun-fact` |
| Logic | AWS Lambda (Python, boto3) |
| Data | Amazon DynamoDB, `CloudFacts` table |
| Security | Least-privilege IAM role, CORS limited to one origin |
| Monitoring | Amazon CloudWatch Logs |
| CI/CD | GitHub Actions (publishes the `web/` folder) |

All AWS resources run in the **Asia Pacific (Sydney) `ap-southeast-2`** region.

## How it works

1. The user clicks **Tampilkan fakta** (Show a fact).
2. The page calls `GET /fun-fact` on API Gateway.
3. Lambda picks a random ID (`01`–`05`) and reads the fact from the `CloudFacts` table with `GetItem`.
4. Lambda returns JSON such as `{"fact": "Amazon DynamoDB diluncurkan pada Januari 2012."}`. The facts themselves are written in Indonesian.

![API response](docs/01-api-response.png)

## Security: least privilege

At first, Lambda was denied when reading the table because its role had no permission yet.

![Lambda denied before the permission was added](docs/02-access-denied.png)

I added a policy that only allows `dynamodb:GetItem` on the `CloudFacts` table ([iam-policy.json](iam-policy.json)), and the function then worked.

![Lambda succeeds after the permission was added](docs/03-access-granted.png)

## Challenge: CORS

Once the page was live on GitHub Pages, the button failed to show a fact. The browser console showed that the API request actually succeeded (`200 OK`), but the browser blocked the response because the API did not send an `Access-Control-Allow-Origin` header.

![Request blocked by CORS](docs/04-cors-blocked.png)

I configured CORS on API Gateway to allow only the `https://nizar4code.github.io` origin with the `GET` method, instead of `*`, so other sites cannot use this API from their visitors' browsers.

![Fact shown after CORS was configured](docs/05-cors-allowed.png)

## How to deploy

1. **DynamoDB:** create a `CloudFacts` table with partition key `FactID` (String), then load the data:
   ```bash
   aws dynamodb batch-write-item --request-items file://facts.json --region ap-southeast-2
   ```
2. **IAM:** create a Lambda role with basic logging permission (`AWSLambdaBasicExecutionRole`) and the policy from [iam-policy.json](iam-policy.json). Replace `123456789012` with your own Account ID.
3. **Lambda:** create a Python function with the code in [lambda_function.py](lambda_function.py), handler `lambda_function.lambda_handler`, and the role from step 2.
4. **API Gateway:** create an HTTP API with a `GET /fun-fact` route integrated with Lambda, then configure CORS for the origin that hosts the page.
5. **Frontend:** set `API_URL` in [web/index.html](web/index.html) to your API URL. Under **Settings → Pages**, choose **Source: GitHub Actions**, then push to `main`. The [pages.yml](.github/workflows/pages.yml) workflow publishes the `web/` folder.

## Future improvements

- Move hosting to AWS Amplify (the [amplify.yml](amplify.yml) configuration is ready) once AWS account verification is complete.
- Write the infrastructure as code (CloudFormation or Terraform) so the whole stack can be recreated with one command.
- Replace the hard-coded fact count (`TOTAL_FACTS = 5`) so new facts added to the table show up automatically.

## Cost control

The app is fully serverless, so it costs nothing while idle; charges only come from actual requests. To keep it that way:

- **API throttling:** the `$default` stage allows at most 2 requests per second (burst 5). Extra requests get `429 Too Many Requests` before they reach Lambda or DynamoDB.
- **On-demand DynamoDB:** the table is billed per request, with no capacity reserved around the clock.
- **Log retention:** Lambda logs in CloudWatch are kept for 1 week instead of forever.
- **Budget alert:** an AWS Budgets zero-spend budget emails me as soon as any cost appears.