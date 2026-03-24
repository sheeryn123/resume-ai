import { RecommendationBadge } from '../Common/Badge';

export default function RankingTable({ ranking, onViewDetails, onCompare, selectedIds, onToggleSelect }) {
  if (!ranking?.results?.length) {
    return <p className="text-gray-500 text-center py-8">No ranking results yet.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead>
          <tr className="border-b border-gray-200 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
            {onToggleSelect && <th className="py-3 px-4 w-10">Compare</th>}
            <th className="py-3 px-4">Rank</th>
            <th className="py-3 px-4">Candidate</th>
            <th className="py-3 px-4">Overall</th>
            <th className="py-3 px-4">Skills</th>
            <th className="py-3 px-4">Experience</th>
            <th className="py-3 px-4">Education</th>
            <th className="py-3 px-4">Semantic</th>
            <th className="py-3 px-4">Recommendation</th>
            <th className="py-3 px-4">Actions</th>
          </tr>
        </thead>
        <tbody>
          {ranking.results.map((result) => (
            <tr key={result.id} className="border-b border-gray-100 hover:bg-gray-50">
              {onToggleSelect && (
                <td className="py-3 px-4">
                  <input
                    type="checkbox"
                    checked={selectedIds?.includes(result.resume_id)}
                    onChange={() => onToggleSelect(result.resume_id)}
                    className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  />
                </td>
              )}
              <td className="py-3 px-4">
                <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-primary-100 text-primary-700 font-semibold text-sm">
                  {result.rank}
                </span>
              </td>
              <td className="py-3 px-4">
                <p className="font-medium text-gray-900">{result.candidate_name || 'Unknown'}</p>
                {result.candidate_email && (
                  <p className="text-xs text-gray-500">{result.candidate_email}</p>
                )}
              </td>
              <td className="py-3 px-4">
                <ScoreCell score={result.overall_score} />
              </td>
              <td className="py-3 px-4">
                <ScoreCell score={result.skill_score} />
              </td>
              <td className="py-3 px-4">
                <ScoreCell score={result.experience_score} />
              </td>
              <td className="py-3 px-4">
                <ScoreCell score={result.education_score} />
              </td>
              <td className="py-3 px-4">
                <ScoreCell score={result.semantic_score} />
              </td>
              <td className="py-3 px-4">
                <RecommendationBadge recommendation={result.recommendation} />
              </td>
              <td className="py-3 px-4">
                <button
                  onClick={() => onViewDetails(result)}
                  className="text-primary-600 hover:text-primary-700 text-sm font-medium"
                >
                  Details
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ScoreCell({ score }) {
  if (score == null) return <span className="text-gray-400 text-sm">-</span>;

  const rounded = Math.round(score);
  let color = 'text-gray-900';
  if (rounded >= 80) color = 'text-green-700';
  else if (rounded >= 60) color = 'text-blue-700';
  else if (rounded >= 40) color = 'text-yellow-700';
  else color = 'text-red-700';

  return <span className={`font-medium text-sm ${color}`}>{rounded}%</span>;
}
