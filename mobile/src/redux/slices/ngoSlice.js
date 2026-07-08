/**
 * NGO Redux slice.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { ngosAPI } from '../../services/api';

export const fetchNGOs = createAsyncThunk('ngo/fetchAll', async (params) => {
  const { data } = await ngosAPI.list(params);
  return data;
});

export const fetchMyNGO = createAsyncThunk('ngo/fetchMy', async (_, { rejectWithValue }) => {
  try {
    const { data } = await ngosAPI.getMy();
    return data;
  } catch (e) {
    return rejectWithValue(e.response?.data?.detail);
  }
});

export const registerNGO = createAsyncThunk('ngo/register', async (ngoData, { rejectWithValue }) => {
  try {
    const { data } = await ngosAPI.register(ngoData);
    return data;
  } catch (e) {
    return rejectWithValue(e.response?.data?.detail);
  }
});

const ngoSlice = createSlice({
  name: 'ngo',
  initialState: { list: [], myNGO: null, isLoading: false, error: null },
  reducers: { clearNGOError: (s) => { s.error = null; } },
  extraReducers: (builder) => {
    builder
      .addCase(fetchNGOs.fulfilled, (s, a) => { s.list = a.payload; })
      .addCase(fetchMyNGO.fulfilled, (s, a) => { s.myNGO = a.payload; })
      .addCase(registerNGO.fulfilled, (s, a) => { s.myNGO = a.payload; });
  },
});

export const { clearNGOError } = ngoSlice.actions;
export default ngoSlice.reducer;
