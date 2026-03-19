const request = require('supertest');
const app = require('../app');

describe('API Endpoints', () => {
  it('should return 200 for index', async () => {
    const res = await request(app).get('/');
    expect(res.statusCode).toEqual(200);
    expect(res.body.status).toBe('success');
  });

  it('should return 200 or 503 for health', async () => {
    const res = await request(app).get('/health');
    // In unit test environment without DB, it might be 503.
    // In CI with live DB, it should be 200.
    expect([200, 503]).toContain(res.statusCode);
  });
});
