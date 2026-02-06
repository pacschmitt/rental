import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import {
    Paper, Typography, Tabs, Tab, Box, Button, TextField,
    Table, TableBody, TableCell, TableHead, TableRow,
    Dialog, DialogTitle, DialogContent, DialogActions, Chip, IconButton
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import api from '../api';

interface TabPanelProps {
    children?: React.ReactNode;
    index: number;
    value: number;
}

function TabPanel(props: TabPanelProps) {
    const { children, value, index, ...other } = props;
    return (
        <div hidden={value !== index} {...other}>
            {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
        </div>
    );
}

const OrderDetail: React.FC = () => {
    const { id } = useParams();
    const navigate = useNavigate();
    const [tab, setTab] = useState(0);
    const queryClient = useQueryClient();
    const [importFile, setImportFile] = useState<File | null>(null);
    const [sheetUrl, setSheetUrl] = useState('');
    const [importMsg, setImportMsg] = useState('');
    const [editingStudent, setEditingStudent] = useState<any>(null);

    const { data: students } = useQuery(['students', id], () => api.get(`/api/orders/${id}/students`).then(res => res.data));
    const { data: order } = useQuery(['order', id], () => api.get(`/api/orders/${id}`).then(res => res.data));

    const generateMutation = useMutation(() => api.post(`/api/orders/${id}/calculate`), {
        onSuccess: () => {
             queryClient.invalidateQueries(['students', id]);
             alert('Recommendations generated!');
        }
    });

    const deleteStudentMutation = useMutation((studentId: number) => api.delete(`/api/orders/students/${studentId}`), {
        onSuccess: () => {
             queryClient.invalidateQueries(['students', id]);
        }
    });

    const updateStudentMutation = useMutation((data: any) => api.put(`/api/orders/students/${data.id}`, data), {
        onSuccess: () => {
            queryClient.invalidateQueries(['students', id]);
            setEditingStudent(null);
        }
    });

    const handleFileUpload = async () => {
        if (!importFile) return;
        const formData = new FormData();
        formData.append('file', importFile);
        try {
            const res = await api.post(`/api/orders/${id}/import/upload`, formData);
            setImportMsg(res.data.message);
            queryClient.invalidateQueries(['students', id]);
        } catch (e) {
            alert('Upload failed');
        }
    };

    const handleSheetImport = async () => {
        try {
            const res = await api.post(`/api/orders/${id}/import/gsheet`, { url: sheetUrl });
            setImportMsg(res.data.message);
            queryClient.invalidateQueries(['students', id]);
        } catch (e) {
            alert('Sheet import failed');
        }
    };

    return (
        <Box>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2, gap: 2 }}>
                <IconButton onClick={() => navigate('/dashboard')}>
                    <ArrowBackIcon />
                </IconButton>
                <Typography variant="h4">Order #{id}</Typography>
            </Box>
            <Typography color="textSecondary">Status: {order?.status}</Typography>

            <Box sx={{ borderBottom: 1, borderColor: 'divider', mt: 2 }}>
                <Tabs value={tab} onChange={(_, v) => setTab(v)}>
                    <Tab label="Students & Import" />
                    <Tab label="Gear Recommendations" />
                </Tabs>
            </Box>

            <TabPanel value={tab} index={0}>
                <Paper sx={{ p: 2, mb: 2 }}>
                    <Typography variant="h6">Import Students</Typography>
                    <Box sx={{ display: 'flex', gap: 2, mt: 2, alignItems: 'center' }}>
                        <input type="file" onChange={e => setImportFile(e.target.files?.[0] || null)} />
                        <Button variant="contained" onClick={handleFileUpload} disabled={!importFile}>Upload Excel/CSV</Button>
                    </Box>
                    <Typography sx={{ my: 1 }}>OR Google Sheet (Public Link)</Typography>
                    <Box sx={{ display: 'flex', gap: 2 }}>
                        <TextField size="small" placeholder="https://docs.google..." value={sheetUrl} onChange={e => setSheetUrl(e.target.value)} sx={{ width: 300 }} />
                        <Button variant="outlined" onClick={handleSheetImport}>Fetch Sheet</Button>
                    </Box>
                    {importMsg && <Typography color="success.main" sx={{ mt: 1 }}>{importMsg}</Typography>}
                </Paper>

                <Paper>
                    <Table size="small">
                        <TableHead>
                            <TableRow>
                                <TableCell>Name</TableCell>
                                <TableCell>Height (cm)</TableCell>
                                <TableCell>Shoe</TableCell>
                                <TableCell>Level</TableCell>
                                <TableCell>Type</TableCell>
                                <TableCell>Actions</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {students?.map((s: any) => (
                                <TableRow key={s.id}>
                                    <TableCell>{s.first_name} {s.last_name}</TableCell>
                                    <TableCell>{s.height_cm}</TableCell>
                                    <TableCell>{s.shoe_mondo_or_eu}</TableCell>
                                    <TableCell>{s.level}</TableCell>
                                    <TableCell>{s.discipline}</TableCell>
                                    <TableCell>
                                        <IconButton size="small" onClick={() => setEditingStudent(s)}><EditIcon fontSize="small"/></IconButton>
                                        <IconButton size="small" color="error" onClick={() => {
                                            if (window.confirm('Delete student?')) deleteStudentMutation.mutate(s.id);
                                        }}><DeleteIcon fontSize="small"/></IconButton>
                                    </TableCell>
                                </TableRow>
                            ))}
                        </TableBody>
                    </Table>
                </Paper>

                <Dialog open={!!editingStudent} onClose={() => setEditingStudent(null)}>
                    <DialogTitle>Edit Student</DialogTitle>
                    <DialogContent>
                        {editingStudent && (
                            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
                                <TextField label="First Name" value={editingStudent.first_name} onChange={e => setEditingStudent({...editingStudent, first_name: e.target.value})} />
                                <TextField label="Last Name" value={editingStudent.last_name} onChange={e => setEditingStudent({...editingStudent, last_name: e.target.value})} />
                                <TextField label="Height (cm)" type="number" value={editingStudent.height_cm} onChange={e => setEditingStudent({...editingStudent, height_cm: Number(e.target.value)})} />
                                <TextField label="Weight (kg)" type="number" value={editingStudent.weight_kg} onChange={e => setEditingStudent({...editingStudent, weight_kg: Number(e.target.value)})} />
                                <TextField label="Shoe Size" value={editingStudent.shoe_mondo_or_eu} onChange={e => setEditingStudent({...editingStudent, shoe_mondo_or_eu: e.target.value})} />
                            </Box>
                        )}
                    </DialogContent>
                    <DialogActions>
                        <Button onClick={() => setEditingStudent(null)}>Cancel</Button>
                        <Button variant="contained" onClick={() => updateStudentMutation.mutate(editingStudent)}>Save</Button>
                    </DialogActions>
                </Dialog>
            </TabPanel>

            <TabPanel value={tab} index={1}>
                <Box sx={{ mb: 2 }}>
                    <Button variant="contained" color="secondary" onClick={() => generateMutation.mutate()}>
                        Generate Recommendations (v0 Algo)
                    </Button>
                </Box>
                <Paper>
                    <Table>
                        <TableHead>
                            <TableRow>
                                <TableCell>Student</TableCell>
                                <TableCell>Target Gear</TableCell>
                                <TableCell align="right">Recommended</TableCell>
                                <TableCell align="right">Actual (Editable)</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {students?.map((s: any) => {
                                const reco = s.gear_recommendation;
                                const actual = s.gear_actual || {};
                                return (
                                <React.Fragment key={s.id}>
                                    <TableRow sx={{ '& > *': { borderBottom: 'unset' }, background: '#fafafa' }}>
                                        <TableCell rowSpan={4} sx={{ verticalAlign: 'top', fontWeight: 'bold' }}>
                                            {s.first_name} {s.last_name}
                                            <br/>
                                            <Chip label={s.discipline} size="small" color={s.discipline === 'SKI' ? 'primary' : 'warning'} />
                                        </TableCell>
                                        <TableCell>Boot Size</TableCell>
                                        <TableCell align="right"><b>{reco?.recommended_boot_size || '-'}</b></TableCell>
                                        <TableCell align="right">
                                             <ActualInput id={s.id} field="actual_boot_size" val={actual.actual_boot_size} placeholder={reco?.recommended_boot_size} />
                                        </TableCell>
                                    </TableRow>
                                    <TableRow>
                                        <TableCell>Ski Length</TableCell>
                                        <TableCell align="right"><b>{reco?.recommended_ski_length_cm || '-'}</b> cm</TableCell>
                                        <TableCell align="right">
                                            <ActualInput id={s.id} field="actual_ski_length_cm" val={actual.actual_ski_length_cm} placeholder={reco?.recommended_ski_length_cm} type="number" />
                                        </TableCell>
                                    </TableRow>
                                    <TableRow>
                                        <TableCell>Poles</TableCell>
                                        <TableCell align="right"><b>{reco?.recommended_pole_length_cm || '-'}</b> cm</TableCell>
                                        <TableCell align="right">
                                            <ActualInput id={s.id} field="actual_pole_length_cm" val={actual.actual_pole_length_cm} placeholder={reco?.recommended_pole_length_cm} type="number" />
                                        </TableCell>
                                    </TableRow>
                                    <TableRow sx={{ borderBottom: '2px solid #ddd' }}>
                                        <TableCell>Helmet</TableCell>
                                        <TableCell align="right"><b>{reco?.recommended_helmet_size || '-'}</b></TableCell>
                                        <TableCell align="right">
                                            <ActualInput id={s.id} field="actual_helmet_size" val={actual.actual_helmet_size} placeholder={reco?.recommended_helmet_size} />
                                        </TableCell>
                                    </TableRow>
                                </React.Fragment>
                            )})}
                        </TableBody>
                    </Table>
                </Paper>
            </TabPanel>
        </Box>
    );
};

// Simple inline edit component
const ActualInput = ({ id, field, val, placeholder, type = "text" }: any) => {
    const [value, setValue] = useState(val || '');
    const mutation = useMutation((v: any) => api.put(`/api/orders/students/${id}/actual`, { [field]: v }));

    const handleBlur = () => {
        if (value != val) {
            mutation.mutate(value);
        }
    };

    return (
        <TextField
            variant="standard"
            size="small"
            value={value}
            placeholder={String(placeholder || '')}
            onChange={(e) => setValue(e.target.value)}
            onBlur={handleBlur}
            type={type}
            sx={{ width: 80, textAlign: 'right' }}
        />
    )
}

export default OrderDetail;
