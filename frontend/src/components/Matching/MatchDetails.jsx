import Modal from '../Common/Modal';
import { RecommendationBadge } from '../Common/Badge';
import ScoreBreakdown from './ScoreBreakdown';
import Badge from '../Common/Badge';

export default function MatchDetails({ match, isOpen, onClose }) {
  if (!match) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Match Details" size="lg">
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">
              {match.candidate_name || 'Unknown Candidate'}
            </h3>
            {match.candidate_email && (
              <p className="text-sm text-gray-500">{match.candidate_email}</p>
            )}
          </div>
          <div className="text-right">
            <p className="text-3xl font-bold text-gray-900">
              {Math.round(match.overall_score)}%
            </p>
            <RecommendationBadge recommendation={match.recommendation} />
          </div>
        </div>

        <ScoreBreakdown
          semantic={match.semantic_score}
          skills={match.skill_score}
          experience={match.experience_score}
          education={match.education_score}
          certifications={match.certification_score}
        />

        {match.matched_skills?.length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Matched Skills</h4>
            <div className="flex flex-wrap gap-1.5">
              {match.matched_skills.map((skill, i) => (
                <Badge key={i} color="green">{skill}</Badge>
              ))}
            </div>
          </div>
        )}

        {match.missing_skills?.length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Missing Skills</h4>
            <div className="flex flex-wrap gap-1.5">
              {match.missing_skills.map((skill, i) => (
                <Badge key={i} color="red">{skill}</Badge>
              ))}
            </div>
          </div>
        )}

        {match.score_breakdown && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">Detailed Breakdown</h4>
            <div className="bg-gray-50 rounded-lg p-4 text-sm">
              {Object.entries(match.score_breakdown).map(([category, details]) => (
                <div key={category} className="mb-3 last:mb-0">
                  <p className="font-medium text-gray-700 capitalize">{category}</p>
                  {details && typeof details === 'object' && (
                    <div className="ml-4 mt-1 text-gray-500">
                      {details.reason && <p>Reason: {details.reason}</p>}
                      {details.matched_required && (
                        <p>Matched: {details.matched_required.length} required</p>
                      )}
                      {details.missing_required && (
                        <p>Missing: {details.missing_required.length} required</p>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
}
