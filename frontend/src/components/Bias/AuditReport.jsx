import { AlertTriangle, CheckCircle, Info } from 'lucide-react';
import Badge from '../Common/Badge';
import FairnessChart from './FairnessChart';

export default function AuditReport({ audit }) {
  if (!audit) return null;

  const hasSeverityHigh = audit.flagged_issues?.some((i) => i.severity === 'high');
  const hasSeverityMedium = audit.flagged_issues?.some((i) => i.severity === 'medium');

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">Bias Audit Report</h3>
          <p className="text-sm text-gray-500 mt-1">
            Protected attribute: <span className="font-medium capitalize">{audit.protected_attribute}</span>
            {' | '}
            Candidates: {audit.total_candidates}
          </p>
        </div>
        <div>
          {hasSeverityHigh ? (
            <Badge color="red">High Risk</Badge>
          ) : hasSeverityMedium ? (
            <Badge color="yellow">Review Needed</Badge>
          ) : (
            <Badge color="green">Fair</Badge>
          )}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <MetricCard
          label="Demographic Parity"
          value={audit.demographic_parity}
          threshold={0.8}
        />
        <MetricCard
          label="Disparate Impact Ratio"
          value={audit.disparate_impact_ratio}
          threshold={0.8}
        />
        <MetricCard
          label="Equalized Odds"
          value={audit.equalized_odds}
          threshold={0.8}
        />
      </div>

      {audit.group_metrics?.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Group Metrics</h4>
          <FairnessChart groupMetrics={audit.group_metrics} />
        </div>
      )}

      {audit.flagged_issues?.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Flagged Issues</h4>
          <div className="space-y-2">
            {audit.flagged_issues.map((issue, i) => (
              <div
                key={i}
                className={`flex items-start gap-3 p-3 rounded-lg ${
                  issue.severity === 'high' ? 'bg-red-50' : 'bg-yellow-50'
                }`}
              >
                <AlertTriangle
                  className={`w-5 h-5 mt-0.5 ${
                    issue.severity === 'high' ? 'text-red-500' : 'text-yellow-500'
                  }`}
                />
                <div>
                  <p className="text-sm font-medium text-gray-900 capitalize">
                    {issue.issue_type?.replace(/_/g, ' ')}
                  </p>
                  <p className="text-sm text-gray-600">{issue.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {audit.recommendations?.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Recommendations</h4>
          <div className="space-y-2">
            {audit.recommendations.map((rec, i) => (
              <div key={i} className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
                <Info className="w-5 h-5 text-blue-500 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-gray-700">{rec}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function MetricCard({ label, value, threshold }) {
  const numVal = typeof value === 'number' ? value : 0;
  const passes = numVal >= threshold;

  return (
    <div className="card">
      <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">{label}</p>
      <div className="flex items-center gap-2">
        <p className={`text-2xl font-bold ${passes ? 'text-green-700' : 'text-red-700'}`}>
          {numVal.toFixed(3)}
        </p>
        {passes ? (
          <CheckCircle className="w-5 h-5 text-green-500" />
        ) : (
          <AlertTriangle className="w-5 h-5 text-red-500" />
        )}
      </div>
      <p className="text-xs text-gray-400 mt-1">Threshold: {threshold}</p>
    </div>
  );
}
