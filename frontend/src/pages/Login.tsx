import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { TextField, Button, Paper, Typography, Box } from '@mui/material';
import api from '../api';

const Login: React.FC = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            const formData = new FormData();
            formData.append('username', email); // OAuth2 spec uses 'username'
            formData.append('password', password);
            const res = await api.post('/token', formData);
            localStorage.setItem('token', res.data.access_token);
            navigate('/dashboard');
        } catch (err) {
            setError('Invalid credentials');
        }
    };

    return (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 10 }}>
            <Paper sx={{ p: 4, width: 400 }}>
                <Typography variant="h5" mb={2}>Login</Typography>
                <form onSubmit={handleLogin}>
                    <TextField
                        fullWidth label="Email" margin="normal"
                        value={email} onChange={e => setEmail(e.target.value)}
                    />
                    <TextField
                        fullWidth label="Password" type="password" margin="normal"
                        value={password} onChange={e => setPassword(e.target.value)}
                    />
                    {error && <Typography color="error">{error}</Typography>}
                    <Button fullWidth variant="contained" type="submit" sx={{ mt: 2 }}>Login</Button>
                </form>
                <Typography variant="caption" display="block" sx={{ mt: 2, color: 'text.secondary' }}>
                   Demo Admin: admin@rental.com / admin<br/>
                   Demo Client: client@valtho.com / client
                </Typography>
            </Paper>
        </Box>
    );
};

export default Login;
