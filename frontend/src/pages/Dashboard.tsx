import React from 'react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { Typography, Paper, Table, TableBody, TableCell, TableHead, TableRow, Button, Box } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import api from '../api';

const Dashboard: React.FC = () => {
    const navigate = useNavigate();
    const queryClient = useQueryClient();
    const { data: orders } = useQuery('orders', () => api.get('/api/orders').then(res => res.data));
    const { data: me } = useQuery('me', () => api.get('/api/me').then(res => res.data));

    const createOrder = async () => {
        const res = await api.post('/api/orders');
        navigate(`/order/${res.data.id}`);
    };

    const deleteMutation = useMutation((id: number) => api.delete(`/api/orders/${id}`), {
        onSuccess: () => {
            queryClient.invalidateQueries('orders');
        },
        onError: (err: any) => {
            alert(`Error deleting order: ${err.response?.data?.detail || 'Unknown error'}`);
        }
    });

    const handleDelete = (id: number) => {
        if (window.confirm('Are you sure you want to delete this order?')) {
            deleteMutation.mutate(id);
        }
    };

    return (
        <div>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Typography variant="h4">My Orders</Typography>
                <Button variant="contained" onClick={createOrder}>New Order</Button>
            </Box>

            <Paper>
                <Table>
                    <TableHead>
                        <TableRow>
                            <TableCell>ID</TableCell>
                            <TableCell>Client ID</TableCell>
                            <TableCell>Date</TableCell>
                            <TableCell>Status</TableCell>
                            <TableCell>Students</TableCell>
                            <TableCell>Action</TableCell>
                        </TableRow>
                    </TableHead>
                    <TableBody>
                        {orders?.map((order: any) => (
                            <TableRow key={order.id}>
                                <TableCell>{order.id}</TableCell>
                                <TableCell>{order.client_id}</TableCell>
                                <TableCell>{new Date(order.created_at).toLocaleDateString()}</TableCell>
                                <TableCell>{order.status}</TableCell>
                                <TableCell>{order.student_count}</TableCell>
                                <TableCell>
                                    <Button onClick={() => navigate(`/order/${order.id}`)}>Manage</Button>
                                    <Button color="error" onClick={() => handleDelete(order.id)}>Delete</Button>
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </Paper>
        </div>
    );
};

export default Dashboard;
