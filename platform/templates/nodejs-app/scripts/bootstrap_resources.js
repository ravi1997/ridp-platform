const { Client } = require('pg');
const { S3Client, HeadBucketCommand, CreateBucketCommand } = require('@aws-sdk/client-s3');

const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

async function withRetry(fn, options = { maxRetries: 30, delayMs: 2000 }) {
  for (let i = 0; i < options.maxRetries; i++) {
    try {
      return await fn();
    } catch (err) {
      if (i === options.maxRetries - 1) throw err;
      await sleep(options.delayMs);
    }
  }
}

async function waitForPostgres(host, port, user, password) {
  console.log(`⏳ Waiting for PostgreSQL at ${host}:${port}...`);
  try {
    await withRetry(async () => {
      const client = new Client({ host, port, user, password, database: 'postgres' });
      await client.connect();
      const res = await client.query('SELECT version()');
      console.log(`✅ Connected to: ${res.rows[0].version}`);
      await client.end();
    });
    console.log('✅ PostgreSQL is reachable!');
    return true;
  } catch (err) {
    console.error('❌ Failed to connect to PostgreSQL after multiple attempts:', err.message);
    process.exit(1);
  }
}

async function createDatabaseAndRole(host, port, adminUser, adminPass, dbname, appUser, appPass) {
  console.log(`🔍 Checking database '${dbname}' and role '${appUser}'...`);
  const client = new Client({ host, port, user: adminUser, password: adminPass, database: 'postgres' });
  await client.connect();

  try {
    const roleRes = await client.query('SELECT 1 FROM pg_roles WHERE rolname = $1', [appUser]);
    if (roleRes.rowCount === 0) {
      console.log(`✨ Creating role '${appUser}'...`);
      await client.query(`CREATE ROLE ${appUser} WITH LOGIN PASSWORD '${appPass}'`);
      console.log(`✅ Role '${appUser}' created successfully.`);
    } else {
      console.log(`✅ Role '${appUser}' already exists.`);
    }

    const dbRes = await client.query('SELECT 1 FROM pg_catalog.pg_database WHERE datname = $1', [dbname]);
    if (dbRes.rowCount === 0) {
      console.log(`✨ Creating database '${dbname}'...`);
      await client.query(`CREATE DATABASE ${dbname} OWNER ${appUser}`);
      console.log(`✅ Database '${dbname}' created successfully.`);
      await client.query(`GRANT ALL PRIVILEGES ON DATABASE ${dbname} TO ${appUser}`);
    } else {
      console.log(`✅ Database '${dbname}' already exists.`);
    }
  } finally {
    await client.end();
  }
}

async function waitForS3(endpoint, accessKey, secretKey, options) {
  console.log(`⏳ Waiting for S3 Garage at ${endpoint}...`);
  const s3 = new S3Client({
    endpoint,
    region: 'us-east-1',
    credentials: { accessKeyId: accessKey, secretAccessKey: secretKey },
    forcePathStyle: true
  });
  
  try {
    await withRetry(async () => {
      // Dummy check: list_buckets equivalent via head_bucket on a dummy name
      // This verifies the connection and credentials
      await s3.send(new HeadBucketCommand({ Bucket: 'health-check' })).catch(e => {
        // If it's a 404/NotFound, it means the connection works but bucket doesn't exist
        // which is exactly what we want to verify connectivity.
        if (e.name === 'NotFound' || e.$metadata?.httpStatusCode === 404) return;
        throw e;
      });
    }, options);
    console.log('✅ S3 Garage is reachable!');
    return s3;
  } catch (err) {
    console.error('❌ Failed to connect to S3 Garage after multiple attempts:', err.message);
    process.exit(1);
  }
}

async function createBuckets(s3Client, bucketsStr) {
  if (!bucketsStr) return;
  const buckets = bucketsStr.split(',').map(b => b.trim()).filter(b => b);

  for (const bucket of buckets) {
    try {
      await s3Client.send(new HeadBucketCommand({ Bucket: bucket }));
      console.log(`✅ Bucket '${bucket}' already exists.`);
    } catch (err) {
      if (err.name === 'NotFound') {
        console.log(`✨ Creating bucket '${bucket}'...`);
        await s3Client.send(new CreateBucketCommand({ Bucket: bucket }));
        console.log(`✅ Bucket '${bucket}' created successfully.`);
      } else {
        console.error(`❌ Error checking bucket '${bucket}':`, err);
      }
    }
  }
}

async function main() {
  console.log('--------------------------------------------------');
  console.log('🚀 Starting Project Bootstrap Process (Node.js)');
  console.log('--------------------------------------------------');

  const s3Retries = parseInt(process.env.S3_BOOTSTRAP_MAX_RETRIES || '30');

  const targetDb = process.env.PROJECT_DB;
  const pgHost = process.env.PG_HOST || 'shared-postgres';
  const pgPort = process.env.PG_PORT || '5432';
  const pgUser = process.env.SHARED_POSTGRES_USER || 'postgres';
  const pgPass = process.env.SHARED_POSTGRES_PASSWORD || 'postgres';
  
  const projectName = process.env.PROJECT_NAME || 'my_project';
  const appDbUser = process.env.APP_DB_USER || `${projectName}_user`;
  const appDbPass = process.env.APP_DB_PASSWORD || `${projectName}_pass`;

  if (targetDb) {
    await waitForPostgres(pgHost, pgPort, pgUser, pgPass);
    await createDatabaseAndRole(pgHost, pgPort, pgUser, pgPass, targetDb, appDbUser, appDbPass);
  }

  const s3Endpoint = process.env.S3_ENDPOINT_URL || 'http://shared-s3:3900';
  const s3Access = process.env.SHARED_S3_ACCESS_KEY || 'admin';
  const s3Secret = process.env.SHARED_S3_SECRET_KEY || 'admin';
  const s3Buckets = process.env.S3_BUCKETS;

  if (s3Buckets) {
    const s3Client = await waitForS3(s3Endpoint, s3Access, s3Secret, { maxRetries: s3Retries });
    await createBuckets(s3Client, s3Buckets);
  }

  console.log('--------------------------------------------------');
  console.log('🎉 Bootstrap complete! Your project infrastructure is ready.');
  console.log('--------------------------------------------------');
}

main().catch(err => {
  console.error('Bootstrap Failed:', err);
  process.exit(1);
});
