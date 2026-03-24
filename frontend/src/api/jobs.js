import client from './client';

export const jobApi = {
  create: (data) => client.post('/jobs/', data),
  list: (activeOnly = false) => client.get('/jobs/', { params: { active_only: activeOnly } }),
  get: (id) => client.get(`/jobs/${id}`),
  update: (id, data) => client.put(`/jobs/${id}`, data),
  delete: (id) => client.delete(`/jobs/${id}`),
};
