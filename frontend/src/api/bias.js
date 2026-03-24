import client from './client';

export const biasApi = {
  runAudit: (data) => client.post('/bias/audit', data),
  getAudit: (auditId) => client.get(`/bias/audit/${auditId}`),
  listAudits: (jobId) => client.get(`/bias/audits/${jobId}`),
  anonymize: (resumeId, config) => client.post(`/bias/anonymize/${resumeId}`, config),
  bulkAnonymize: (resumeIds) => client.post('/bias/anonymize-bulk', resumeIds),
  getDashboard: () => client.get('/analytics/dashboard'),
  getSkillsDistribution: () => client.get('/analytics/skills-distribution'),
  getExperienceDistribution: () => client.get('/analytics/experience-distribution'),
  getMatchingStats: (jobId) => client.get(`/analytics/matching-stats/${jobId}`),
};
