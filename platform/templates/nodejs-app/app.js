const express = require('express');
const { Pool } = require('pg');
const { S3Client, ListBucketsCommand } = require('@aws-sdk/client-s3');
const pino = require('pino');
const pinoHttp = require('pino-http');
const { z } = require('zod');

// 1. Zod Environment Validation
const envSchema = z.object({
  PROJECT_NAME: z.string().default('my_project'),
  DATABASE_URL: z.string().url(),
  S3_ENDPOINT_URL: z.string().url(),
  SHARED_S3_ACCESS_KEY: z.string(),
  SHARED_S3_SECRET_KEY: z.string(),
  PORT: z.string().regex(/^\d+$/).default('3000')
});

let env;
try {
  env = envSchema.parse(process.env);
} catch (err) {
  console.error("❌ Environment validation failed:", err.errors);
  process.exit(1);
}

// 2. Structured JSON Logging Setup
const logger = pino({ level: 'info' });

// 3. PostgreSQL Pool Initialization
const pool = new Pool({
  connectionString: env.DATABASE_URL
});
pool.on('error', (err) => logger.error({ err }, 'Unexpected error on idle pg client'));

// 4. S3 Client Initialization
const s3 = new S3Client({
  endpoint: env.S3_ENDPOINT_URL,
  region: 'us-east-1',
  credentials: {
    accessKeyId: env.SHARED_S3_ACCESS_KEY,
    secretAccessKey: env.SHARED_S3_SECRET_KEY
  },
  forcePathStyle: true
});

// 5. Express App Setup
const app = express();
app.use(pinoHttp({ logger }));
app.use(express.json());

// Routes
app.get('/health', async (req, res) => {
  const checks = {};
  let status = 200;

  try {
    // Check DB health
    await pool.query('SELECT 1');
    checks.database = 'ok';
  } catch (error) {
    req.log.error({ err: error }, 'DB health check failed');
    checks.database = 'error';
    status = 503;
  }

  try {
    // Check S3 connectivity (listBuckets is a good connection test)
    await s3.send(new ListBucketsCommand({}));
    checks.s3 = 'ok';
  } catch (error) {
    req.log.error({ err: error }, 'S3 health check failed');
    checks.s3 = 'error';
    status = 503;
  }

  res.status(status).send({ 
    status: status === 200 ? 'success' : 'error', 
    checks 
  });
});

app.get('/', (req, res) => {
  res.send({ 
    status: 'success', 
    project: env.PROJECT_NAME,
    message: 'Node.js Express App Running with pg & s3 configured!' 
  });
});

module.exports = app;
