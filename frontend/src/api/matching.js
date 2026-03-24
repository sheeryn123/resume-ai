import client from './client';

export const matchingApi = {
  match: (data) => client.post('/matching/match', data),
  getRanking: (jobId) => client.get(`/matching/ranking/${jobId}`),
  compare: (jobId, resumeIds) =>
    client.get(`/matching/compare/${jobId}`, {
      params: { resume_ids: resumeIds.join(',') },
    }),
  getDetail: (matchId) => client.get(`/matching/detail/${matchId}`),
};
