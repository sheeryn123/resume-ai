import { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { biasApi } from '../api/bias';
import { useJobStore } from '../stores/jobStore';
import Loading from '../components/Common/Loading';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16'];

export default function AnalyticsPage() {
  const [skillsData, setSkillsData] = useState(null);
  const [experienceData, setExperienceData] = useState(null);
  const [matchingStats, setMatchingStats] = useState(null);
  const [selectedJobId, setSelectedJobId] = useState('');
  const [loading, setLoading] = useState(true);
  const { jobs, fetchJobs } = useJobStore();

  useEffect(() => {
    fetchJobs();
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [skillsRes, expRes] = await Promise.all([
        biasApi.getSkillsDistribution(),
        biasApi.getExperienceDistribution(),
      ]);
      setSkillsData(skillsRes.data);
      setExperienceData(expRes.data);
    } catch (err) {
      console.error('Failed to load analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadMatchingStats = async (jobId) => {
    if (!jobId) {
      setMatchingStats(null);
      return;
    }
    try {
      const res = await biasApi.getMatchingStats(jobId);
      setMatchingStats(res.data);
    } catch {
      setMatchingStats(null);
    }
  };

  const handleJobSelect = (jobId) => {
    setSelectedJobId(jobId);
    loadMatchingStats(jobId);
  };

  if (loading) return <Loading message="Loading analytics..." />;

  const expRangeData = experienceData?.by_range
    ? Object.entries(experienceData.by_range).map(([range, count]) => ({ name: range, count }))
    : [];

  const categoryData = skillsData?.categories?.map((c, i) => ({
    name: c.name,
    value: c.count,
    color: COLORS[i % COLORS.length],
  })) || [];

  const scoreDistData = matchingStats?.score_distribution
    ? Object.entries(matchingStats.score_distribution).map(([range, count]) => ({ range, count }))
    : [];

  return (
    <div>
      <h1 className="page-title mb-6">Analytics</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Skills</h3>
          {skillsData?.top_skills?.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={skillsData.top_skills.slice(0, 10)} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis type="number" tick={{ fontSize: 12 }} />
                <YAxis dataKey="name" type="category" tick={{ fontSize: 11 }} width={100} />
                <Tooltip />
                <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-sm">No skill data available yet.</p>
          )}
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Skill Categories</h3>
          {categoryData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100}>
                  {categoryData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-sm">No category data available.</p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Experience Distribution</h3>
          {expRangeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={expRangeData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-sm">No experience data available.</p>
          )}
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Experience Levels</h3>
          {experienceData?.by_level && Object.keys(experienceData.by_level).length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie
                  data={Object.entries(experienceData.by_level).map(([name, value], i) => ({
                    name,
                    value,
                    color: COLORS[i % COLORS.length],
                  }))}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                >
                  {Object.entries(experienceData.by_level).map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-sm">No level data available.</p>
          )}
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Matching Statistics</h3>
        <div className="flex items-center gap-4 mb-4">
          <select
            value={selectedJobId}
            onChange={(e) => handleJobSelect(e.target.value)}
            className="input-field max-w-md"
          >
            <option value="">-- Select a job --</option>
            {jobs.map((job) => (
              <option key={job.id} value={job.id}>{job.title}</option>
            ))}
          </select>
        </div>

        {matchingStats ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-3">Score Distribution</h4>
              {scoreDistData.length > 0 ? (
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={scoreDistData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-gray-500 text-sm">No matching data.</p>
              )}
            </div>

            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-3">Average Scores</h4>
              {matchingStats.average_scores && (
                <div className="space-y-3">
                  {Object.entries(matchingStats.average_scores).map(([key, val]) => (
                    <div key={key} className="flex items-center gap-3">
                      <span className="text-sm text-gray-600 w-24 capitalize">{key}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-primary-500 h-2 rounded-full"
                          style={{ width: `${Math.min(100, val)}%` }}
                        />
                      </div>
                      <span className="text-sm font-medium text-gray-700 w-12 text-right">{val}%</span>
                    </div>
                  ))}
                </div>
              )}

              {matchingStats.top_missing_skills?.length > 0 && (
                <div className="mt-6">
                  <h4 className="text-sm font-semibold text-gray-700 mb-2">Most Commonly Missing Skills</h4>
                  <div className="space-y-1">
                    {matchingStats.top_missing_skills.map((item, i) => (
                      <div key={i} className="flex justify-between text-sm">
                        <span className="text-gray-600">{item.skill}</span>
                        <span className="text-gray-400">{item.count} candidates</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : selectedJobId ? (
          <p className="text-gray-500 text-sm">No matching data for this job yet.</p>
        ) : (
          <p className="text-gray-500 text-sm">Select a job to view matching statistics.</p>
        )}
      </div>
    </div>
  );
}
