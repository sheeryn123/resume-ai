import { useState, useEffect } from 'react';
import { useJobStore } from '../stores/jobStore';
import { useMatchStore } from '../stores/matchStore';
import Button from '../components/Common/Button';
import Loading from '../components/Common/Loading';
import RankingTable from '../components/Matching/RankingTable';
import ComparisonMatrix from '../components/Matching/ComparisonMatrix';
import MatchDetails from '../components/Matching/MatchDetails';
import toast from 'react-hot-toast';

export default function MatchingPage() {
  const { jobs, fetchJobs } = useJobStore();
  const { ranking, comparison, loading, runMatch, fetchRanking, fetchComparison, clearRanking } = useMatchStore();
  const [selectedJobId, setSelectedJobId] = useState('');
  const [selectedMatch, setSelectedMatch] = useState(null);
  const [selectedForCompare, setSelectedForCompare] = useState([]);
  const [useAnonymized, setUseAnonymized] = useState(false);
  const [view, setView] = useState('ranking');

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const handleRunMatch = async () => {
    if (!selectedJobId) {
      toast.error('Select a job description first');
      return;
    }
    const result = await runMatch({
      job_id: parseInt(selectedJobId),
      use_anonymized: useAnonymized,
    });
    if (result) {
      toast.success(`Matched ${result.length} candidates`);
      await fetchRanking(parseInt(selectedJobId));
    }
  };

  const handleJobChange = async (jobId) => {
    setSelectedJobId(jobId);
    setSelectedForCompare([]);
    if (jobId) {
      await fetchRanking(parseInt(jobId));
    } else {
      clearRanking();
    }
  };

  const handleCompare = async () => {
    if (selectedForCompare.length < 2) {
      toast.error('Select at least 2 candidates to compare');
      return;
    }
    await fetchComparison(parseInt(selectedJobId), selectedForCompare);
    setView('comparison');
  };

  const toggleCompareSelect = (resumeId) => {
    setSelectedForCompare((prev) =>
      prev.includes(resumeId) ? prev.filter((id) => id !== resumeId) : [...prev, resumeId]
    );
  };

  return (
    <div>
      <h1 className="page-title mb-6">Candidate Matching</h1>

      <div className="card mb-6">
        <div className="flex items-end gap-4">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-1">Select Job Description</label>
            <select
              value={selectedJobId}
              onChange={(e) => handleJobChange(e.target.value)}
              className="input-field"
            >
              <option value="">-- Select a job --</option>
              {jobs.map((job) => (
                <option key={job.id} value={job.id}>
                  {job.title} {job.company ? `(${job.company})` : ''}
                </option>
              ))}
            </select>
          </div>
          <label className="flex items-center gap-2 pb-2">
            <input
              type="checkbox"
              checked={useAnonymized}
              onChange={(e) => setUseAnonymized(e.target.checked)}
              className="rounded border-gray-300 text-primary-600"
            />
            <span className="text-sm text-gray-700">Use anonymized data</span>
          </label>
          <Button onClick={handleRunMatch} loading={loading} disabled={!selectedJobId}>
            Run Matching
          </Button>
        </div>
      </div>

      {ranking && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div className="flex gap-2">
              <button
                className={`px-4 py-2 rounded-lg text-sm font-medium ${
                  view === 'ranking' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
                }`}
                onClick={() => setView('ranking')}
              >
                Ranking ({ranking.total_candidates})
              </button>
              <button
                className={`px-4 py-2 rounded-lg text-sm font-medium ${
                  view === 'comparison' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
                }`}
                onClick={() => setView('comparison')}
              >
                Comparison
              </button>
            </div>
            {view === 'ranking' && selectedForCompare.length >= 2 && (
              <Button size="sm" onClick={handleCompare}>
                Compare Selected ({selectedForCompare.length})
              </Button>
            )}
          </div>

          {loading ? (
            <Loading />
          ) : view === 'ranking' ? (
            <RankingTable
              ranking={ranking}
              onViewDetails={setSelectedMatch}
              selectedIds={selectedForCompare}
              onToggleSelect={toggleCompareSelect}
            />
          ) : (
            <ComparisonMatrix comparison={comparison} />
          )}
        </div>
      )}

      <MatchDetails
        match={selectedMatch}
        isOpen={!!selectedMatch}
        onClose={() => setSelectedMatch(null)}
      />
    </div>
  );
}
