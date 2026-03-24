import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

export default function FairnessChart({ groupMetrics }) {
  if (!groupMetrics?.length) {
    return <p className="text-gray-500 text-sm">No group data available.</p>;
  }

  const chartData = groupMetrics.map((g) => ({
    name: g.group_name?.replace(/_/g, ' '),
    'Selection Rate': parseFloat((g.selection_rate * 100).toFixed(1)),
    'Average Score': parseFloat(g.average_score?.toFixed(1) || 0),
    'Total Count': g.total_count,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h5 className="text-xs font-medium text-gray-500 uppercase mb-3">Selection Rate by Group (%)</h5>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} domain={[0, 100]} />
            <Tooltip />
            <Legend />
            <Bar dataKey="Selection Rate" fill="#3b82f6" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div>
        <h5 className="text-xs font-medium text-gray-500 uppercase mb-3">Average Score by Group</h5>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} domain={[0, 100]} />
            <Tooltip />
            <Legend />
            <Bar dataKey="Average Score" fill="#10b981" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div>
        <h5 className="text-xs font-medium text-gray-500 uppercase mb-3">Group Details</h5>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200 text-left text-xs text-gray-500 uppercase">
                <th className="py-2 px-3">Group</th>
                <th className="py-2 px-3">Total</th>
                <th className="py-2 px-3">Selected</th>
                <th className="py-2 px-3">Selection Rate</th>
                <th className="py-2 px-3">Avg Score</th>
                <th className="py-2 px-3">Std Dev</th>
              </tr>
            </thead>
            <tbody>
              {groupMetrics.map((g, i) => (
                <tr key={i} className="border-b border-gray-50">
                  <td className="py-2 px-3 font-medium text-gray-700 capitalize">
                    {g.group_name?.replace(/_/g, ' ')}
                  </td>
                  <td className="py-2 px-3 text-gray-600">{g.total_count}</td>
                  <td className="py-2 px-3 text-gray-600">{g.selected_count}</td>
                  <td className="py-2 px-3 text-gray-600">{(g.selection_rate * 100).toFixed(1)}%</td>
                  <td className="py-2 px-3 text-gray-600">{g.average_score?.toFixed(1)}</td>
                  <td className="py-2 px-3 text-gray-600">{g.score_std?.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
