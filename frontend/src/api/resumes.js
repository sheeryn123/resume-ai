import client from './client';

export const resumeApi = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return client.post('/resumes/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  uploadBulk: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return client.post('/resumes/upload-bulk', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  list: (page = 1, pageSize = 20) =>
    client.get('/resumes/', { params: { page, page_size: pageSize } }),

  get: (id) => client.get(`/resumes/${id}`),

  reparse: (id) => client.post(`/resumes/${id}/reparse`),

  delete: (id) => client.delete(`/resumes/${id}`),
};
