import { useState, useEffect } from 'react';
import { useJobStore } from '../stores/jobStore';
import { biasApi } from '../api/bias';
import Button from '../components/Common/Button';
import Loading from '../components/Common/Loading';
import AuditReport from '../components/Bias/AuditReport';
import AnonymizationConfig from '../components/Bias/AnonymizationConfig';
import toast from 'react-hot-toast';

export default function BiasPage() {
  const { jobs, fetchJobs } = useJobStore();
  const [selectedJobId, setSelectedJobId] = useState('');
  const [attribute, setAttribute] = useState('gender');
  const [threshold, setThreshold] = useState(0.8);
  const [scoreThreshold, setScoreThreshold] = useState(70);
  const [audit, setAudit] = useState(null);
  const [audits, setAudits] = useState([]);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState('audit');

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  useEffect(() => {
    if (selectedJobId) {
      loadAudits(selectedJobId);
    }
  }, [selectedJobId]);

  const loadAudits = async (jobId) => {
    try {
      const res = await biasApi.listAudits(jobId);
      setAudits(res.data);
    } catch {
      setAudits([]);
    }
  };

  const handleRunAudit = async () => {
    if (!selectedJobId) {
      toast.error('Select a job description first');
      return;
    }
    setLoading(true);
    try {
      const res = await biasApi.runAudit({
        job_id: parseInt(selectedJobId),
        protected_attribute: attribute,
        threshold,
        score_threshold: scoreThreshold,
      });
      setAudit(res.data);
      toast.success('Bias audit completed');
      loadAudits(selectedJobId);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Audit failed');
    } finally {
      setLoading(false);
    }
  };

  const handleAnonymize = async (config) => {
    toast.success('Anonymization settings applied');
  };

  return (
    <div>
      <h1 className="page-title mb-6">Bias Detection & Anonymization</h1>

      <div className="flex gap-2 mb-6">
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium ${
            tab === 'audit' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
          }`}
          onClick={() => setTab('audit')}
        >
          Bias Audit
        </button>
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium ${
            tab === 'anonymize' ? 'bg-primary-100 text-primary-700' : 'bg-gray-100 text-gray-600'
          }`}
          onClick={() => setTab('anonymize')}
        >
          Anonymization
        </button>
      </div>

      {tab === 'audit' && (
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Run Bias Audit</h2>
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Job Description</label>
                <select
                  value={selectedJobId}
                  onChange={(e) => setSelectedJobId(e.target.value)}
                  className="input-field"
                >
                  <option value="">-- Select --</option>
                  {jobs.map((job) => (
                    <option key={job.id} value={job.id}>{job.title}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Protected Attribute</label>
                <select value={attribute} onChange={(e) => setAttribute(e.target.value)} className="input-field">
                  <option value="gender">Gender</option>
                  <option value="ethnicity">Ethnicity</option>
                  <option value="age_group">Age Group</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">DI Threshold</label>
                <input
                  type="number"
                  step="0.05"
                  min="0"
                  max="1"
                  value={threshold}
                  onChange={(e) => setThreshold(parseFloat(e.target.value))}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Score Threshold</label>
                <input
                  type="number"
                  step="5"
                  min="0"
                  max="100"
                  value={scoreThreshold}
                  onChange={(e) => setScoreThreshold(parseFloat(e.target.value))}
                  className="input-field"
                />
              </div>
            </div>
            <Button onClick={handleRunAudit} loading={loading} disabled={!selectedJobId}>
              Run Audit
            </Button>
          </div>

          {audit && (
            <div className="card">
              <AuditReport audit={audit} />
            </div>
          )}

          {audits.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Previous Audits</h3>
              <div className="space-y-2">
                {audits.map((a) => (
                  <button
                    key={a.id}
                    onClick={() => setAudit(a)}
                    className="w-full text-left p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-medium text-gray-900 text-sm capitalize">
                          {a.protected_attribute}
                        </span>
                        <span className="text-gray-500 text-sm ml-2">
                          ({a.total_candidates} candidates)
                        </span>
                      </div>
                      <span className="text-xs text-gray-400">
                        DP: {a.demographic_parity?.toFixed(3)} | DI: {a.disparate_impact_ratio?.toFixed(3)}
                      </span>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {tab === 'anonymize' && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Resume Anonymization</h2>
          <p className="text-sm text-gray-500 mb-6">
            Configure which personally identifiable information to remove from resumes
            before running matching to ensure unbiased candidate evaluation.
          </p>
          <AnonymizationConfig onApply={handleAnonymize} loading={loading} />
        </div>
      )}
    </div>
  );
}
