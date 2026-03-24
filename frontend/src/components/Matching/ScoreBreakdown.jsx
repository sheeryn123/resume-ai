const scoreCategories = [
  { key: 'semantic', label: 'Semantic Match', color: 'bg-blue-500' },
  { key: 'skills', label: 'Skills', color: 'bg-green-500' },
  { key: 'experience', label: 'Experience', color: 'bg-yellow-500' },
  { key: 'education', label: 'Education', color: 'bg-purple-500' },
  { key: 'certifications', label: 'Certifications', color: 'bg-orange-500' },
];

export default function ScoreBreakdown({ semantic, skills, experience, education, certifications }) {
  const scores = { semantic, skills, experience, education, certifications };

  return (
    <div className="space-y-3">
      <h4 className="text-sm font-semibold text-gray-700">Score Breakdown</h4>
      {scoreCategories.map(({ key, label, color }) => {
        const score = scores[key];
        if (score == null) return null;
        const rounded = Math.round(score);

        return (
          <div key={key} className="flex items-center gap-3">
            <span className="text-sm text-gray-600 w-32">{label}</span>
            <div className="flex-1 bg-gray-200 rounded-full h-2.5">
              <div
                className={`${color} h-2.5 rounded-full transition-all duration-500`}
                style={{ width: `${Math.min(100, rounded)}%` }}
              />
            </div>
            <span className="text-sm font-medium text-gray-700 w-12 text-right">{rounded}%</span>
          </div>
        );
      })}
    </div>
  );
}
