import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';
import { useEffect } from 'react';
import LoginForm from '../components/Auth/LoginForm';

export default function LoginPage() {
  const navigate = useNavigate();
  const token = useAuthStore((s) => s.token);

  useEffect(() => {
    if (token) navigate('/', { replace: true });
  }, [token, navigate]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-primary-700">Resume AI</h1>
          <p className="text-gray-500 mt-2">Intelligent Recruitment Analysis Platform</p>
        </div>
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 mb-6">Sign In</h2>
          <LoginForm onSuccess={() => navigate('/')} />
        </div>
      </div>
    </div>
  );
}
