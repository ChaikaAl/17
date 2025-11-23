import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const PrivateRoute = ({ roles = [] }) => {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (roles.length > 0) {
    const hasRole = user.roles.some(role => roles.includes(role) || user.roles.includes('admin'));
    if (!hasRole) {
      return <div className="p-8 text-center text-red-600">У вас нет прав для просмотра этой страницы.</div>;
    }
  }

  return <Outlet />;
};

export default PrivateRoute;
