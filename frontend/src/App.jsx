import React from 'react';
import LiveWorkspace from './LiveWorkspace';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import ProtectedRoute from './routes/ProtectedRoute';

import OrganizerLayout from './layouts/OrganizerLayout';
import DonorLayout from './layouts/DonorLayout';

import Login from './pages/Login';

import OrganizerDashboard from './pages/organizer/OrganizerDashboard';
import DrivesList from './pages/organizer/DrivesList';
import CreateDrive from './pages/organizer/CreateDrive';
import DonorsList from './pages/organizer/DonorsList';
import SmartReminders from './pages/organizer/SmartReminders';
import SimulationLab from './pages/organizer/SimulationLab';
import Analytics from './pages/organizer/Analytics';
import QrCheckin from './pages/organizer/QrCheckin';
import OrganizerSettings from './pages/organizer/OrganizerSettings';

import DonorHome from './pages/donor/DonorHome';
import DriveDetails from './pages/donor/DriveDetails';
import RegistrationConsent from './pages/donor/RegistrationConsent';
import RegistrationConfirmed from './pages/donor/RegistrationConfirmed';
import MyRegistration from './pages/donor/MyRegistration';
import DonorAssistant from './pages/donor/DonorAssistant';

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          {                                 }
          <Route path="/login" element={<Login />} />

          {                   }
          <Route path="/" element={<LiveWorkspace />} />
          <Route path="/register/:token" element={<LiveWorkspace />} />

          {                                                         }
          <Route
            path="/donor"
            element={
              <ProtectedRoute allowedRole="donor">
                <DonorLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<DonorHome />} />
            <Route path="drive/:id" element={<DriveDetails />} />
            <Route path="register" element={<RegistrationConsent />} />
            <Route path="confirmed" element={<RegistrationConfirmed />} />
            <Route path="registration" element={<MyRegistration />} />
            <Route path="assistant" element={<DonorAssistant />} />
          </Route>

          {                                                                 }
          <Route
            path="/organizer"
            element={
              <ProtectedRoute allowedRole="organizer">
                <OrganizerLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<OrganizerDashboard />} />
            <Route path="drives" element={<DrivesList />} />
            <Route path="drives/create" element={<CreateDrive />} />
            <Route path="donors" element={<DonorsList />} />
            <Route path="reminders" element={<SmartReminders />} />
            <Route path="simulation" element={<SimulationLab />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="checkin" element={<QrCheckin />} />
            <Route path="settings" element={<OrganizerSettings />} />
          </Route>

          {                        }
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AppProvider>
  );
}
