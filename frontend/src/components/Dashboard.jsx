import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [users, setUsers] = useState([]);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      if (user?.roles.includes('admin')) {
        try {
          const res = await axios.get('/api/admin/users');
          setUsers(res.data);
        } catch (e) {}
      }
      if (user?.roles.includes('manager')) {
        try {
            const res = await axios.get('/api/manager/dashboard');
            setMsg(res.data.message);
        } catch (e) {}
      }
    };
    fetchData();
  }, [user]);

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-xl font-bold text-gray-800">Система доступа</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">
                {user?.username} ({user?.roles?.join(', ') || 'Нет ролей'})
            </span>
            <button onClick={logout} className="text-red-600 hover:text-red-800">Выход</button>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto py-10 px-4">
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">Личный кабинет</h2>
          <p className="text-gray-600 mb-4">Добро пожаловать! Ваш уровень доступа: <b>{user?.roles?.join(', ') || 'Гость'}</b></p>

          {user?.roles?.includes('admin') && (
            <div className="mt-8">
              <h3 className="text-xl font-semibold mb-3 text-blue-800">Административная панель</h3>
              
              <div className="mb-6 p-4 bg-gray-100 rounded">
                <h4 className="font-bold mb-2">Добавить пользователя</h4>
                <form onSubmit={async (e) => {
                  e.preventDefault();
                  const form = e.target;
                  const newUser = {
                    username: form.username.value,
                    email: form.email.value,
                    password: form.password.value
                  };
                  try {
                    await axios.post('/api/register', newUser);
                    alert('Пользователь создан');
                    form.reset();
                    // Refresh list
                    const res = await axios.get('/api/admin/users');
                    setUsers(res.data);
                  } catch (err) {
                    alert('Ошибка создания');
                  }
                }} className="flex gap-2">
                  <input name="username" placeholder="Логин" className="p-2 border rounded" required />
                  <input name="email" placeholder="Email" className="p-2 border rounded" required />
                  <input name="password" placeholder="Пароль" className="p-2 border rounded" required />
                  <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded">Создать</button>
                </form>
              </div>

              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Пользователь</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Email</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {users.map(u => (
                      <tr key={u.id}>
                        <td className="px-6 py-4 whitespace-nowrap">{u.id}</td>
                        <td className="px-6 py-4 whitespace-nowrap">{u.username}</td>
                        <td className="px-6 py-4 whitespace-nowrap">{u.email}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {user?.roles?.includes('manager') && (
             <div className="mt-8 bg-green-50 p-4 rounded border border-green-200">
                 <h3 className="text-lg font-semibold text-green-800">Панель Менеджера</h3>
                 <p>{msg}</p>
             </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default Dashboard;
