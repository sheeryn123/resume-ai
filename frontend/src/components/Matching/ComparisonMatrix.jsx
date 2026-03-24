import Badge from '../Common/Badge';
import { Check, X } from 'lucide-react';

export default function ComparisonMatrix({ comparison }) {
  if (!comparison?.candidates?.length) {
    return <p className="text-gray-500 text-center py-8">Select candidates to compare.</p>;
  }

  const { candidates, skill_matrix } = comparison;
  const skills = Object.keys(skill_matrix || {}).sort();

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-sm font-semibold text-gray-700 mb-3">Score Comparison</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="py-2 px-3 text-left text-xs font-medium text-gray-500 uppercase">Metric</th>
                {candidates.map((c) => (
                  <th key={c.resume_id} className="py-2 px-3 text-center text-xs font-medium text-gray-500 uppercase">
                    {c.candidate_name || `Candidate ${c.resume_id}`}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {['overall', 'skills', 'experience', 'education', 'semantic', 'certifications'].map((metric) => (
                <tr key={metric} className="border-b border-gray-100">
                  <td className="py-2 px-3 capitalize font-medium text-gray-700">{metric}</td>
                  {candidates.map((c) => {
                    const score = c.scores?.[metric];
                    return (
                      <td key={c.resume_id} className="py-2 px-3 text-center">
                        {score != null ? (
                          <span className={`font-medium ${score >= 70 ? 'text-green-700' : score >= 50 ? 'text-yellow-700' : 'text-red-700'}`}>
                            {Math.round(score)}%
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
              <tr className="border-b border-gray-100">
                <td className="py-2 px-3 font-medium text-gray-700">Experience (years)</td>
                {candidates.map((c) => (
                  <td key={c.resume_id} className="py-2 px-3 text-center text-gray-700">
                    {c.experience_years ?? '-'}
                  </td>
                ))}
              </tr>
              <tr className="border-b border-gray-100">
                <td className="py-2 px-3 font-medium text-gray-700">Education</td>
                {candidates.map((c) => (
                  <td key={c.resume_id} className="py-2 px-3 text-center text-gray-600 text-xs">
                    {c.education || '-'}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {skills.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Skill Matrix</h3>
          <div className="overflow-x-auto max-h-96">
            <table className="w-full text-sm">
              <thead className="sticky top-0 bg-white">
                <tr className="border-b border-gray-200">
                  <th className="py-2 px-3 text-left text-xs font-medium text-gray-500 uppercase">Skill</th>
                  {candidates.map((c) => (
                    <th key={c.resume_id} className="py-2 px-3 text-center text-xs font-medium text-gray-500 uppercase">
                      {c.candidate_name || `#${c.resume_id}`}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {skills.map((skill) => (
                  <tr key={skill} className="border-b border-gray-50">
                    <td className="py-1.5 px-3 text-gray-700">{skill}</td>
                    {candidates.map((c) => (
                      <td key={c.resume_id} className="py-1.5 px-3 text-center">
                        {skill_matrix[skill]?.[c.resume_id] ? (
                          <Check className="w-4 h-4 text-green-600 inline" />
                        ) : (
                          <X className="w-4 h-4 text-gray-300 inline" />
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
