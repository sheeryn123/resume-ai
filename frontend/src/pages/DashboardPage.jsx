import { useEffect, useState } from 'react';
import { FileText, Briefcase, GitCompare, Shield, TrendingUp, Users } from 'lucide-react';
import { biasApi } from '../api/bias';
import Loading from '../components/Common/Loading';

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchStats() {
      try {
        const res = await biasApi.getDashboard();
        setStats(res.data);
      } catch {
        setStats(null);
      } finally {
        setLoading(false);
      }
    }
    fetchStats();
  }, []);

  if (loading) return <Loading message="Loading dashboard..." />;

  const cards = [
    {
      title: 'Total Resumes',
      value: stats?.resumes?.total ?? 0,
      subtitle: `${stats?.resumes?.parsed ?? 0} parsed`,
      icon: FileText,
      color: 'bg-blue-50 text-blue-600',
    },
    {
      title: 'Job Descriptions',
      value: stats?.jobs?.total ?? 0,
      subtitle: `${stats?.jobs?.active ?? 0} active`,
      icon: Briefcase,
      color: 'bg-indigo-50 text-indigo-600',
    },
    {
      title: 'Total Matches',
      value: stats?.matching?.total_matches ?? 0,
      subtitle: `Avg score: ${stats?.matching?.average_score ?? 0}%`,
      icon: GitCompare,
      color: 'bg-green-50 text-green-600',
    },
    {
      title: 'Bias Audits',
      value: stats?.bias_audits?.total ?? 0,
      subtitle: 'Audits run',
      icon: Shield,
      color: 'bg-purple-50 text-purple-600',
    },
  ];

  return (
    <div>
      <h1 className="page-title mb-6">Dashboard</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {cards.map(({ title, value, subtitle, icon: Icon, color }) => (
          <div key={title} className="card">
            <div className="flex items-center gap-3">
              <div className={`p-3 rounded-lg ${color}`}>
                <Icon className="w-6 h-6" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{value}</p>
                <p className="text-sm text-gray-500">{title}</p>
                <p className="text-xs text-gray-400">{subtitle}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Getting Started</h3>
          <div className="space-y-3">
            <Step number={1} title="Upload Resumes" description="Upload PDF or DOCX resumes for automatic parsing and data extraction." />
            <Step number={2} title="Create Job Descriptions" description="Define job requirements with required skills, experience, and education." />
            <Step number={3} title="Run Matching" description="Match candidates to jobs and get ranked results with detailed scores." />
            <Step number={4} title="Audit for Bias" description="Run bias audits to check for fairness in your recruitment process." />
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Platform Features</h3>
          <div className="space-y-3 text-sm text-gray-600">
            <Feature icon={FileText} text="AI-powered resume parsing with NER for skills, education, and experience extraction" />
            <Feature icon={GitCompare} text="Semantic matching using sentence-transformers for accurate JD-to-resume alignment" />
            <Feature icon={Users} text="Side-by-side candidate comparison with skill matrices" />
            <Feature icon={Shield} text="Bias detection with demographic parity and four-fifths rule analysis" />
            <Feature icon={TrendingUp} text="Analytics dashboard with skill distributions and matching statistics" />
          </div>
        </div>
      </div>
    </div>
  );
}

function Step({ number, title, description }) {
  return (
    <div className="flex gap-3">
      <div className="flex-shrink-0 w-7 h-7 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center text-sm font-semibold">
        {number}
      </div>
      <div>
        <p className="font-medium text-gray-900 text-sm">{title}</p>
        <p className="text-xs text-gray-500">{description}</p>
      </div>
    </div>
  );
}

function Feature({ icon: Icon, text }) {
  return (
    <div className="flex items-start gap-2">
      <Icon className="w-4 h-4 text-primary-500 mt-0.5 flex-shrink-0" />
      <p>{text}</p>
    </div>
  );
}
