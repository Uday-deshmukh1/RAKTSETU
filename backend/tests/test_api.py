import os
import tempfile
import unittest
from pathlib import Path

_temp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_temp.name) / "tests.db")
os.environ["SECRET_KEY"] = "test-only-secret-key-with-more-than-thirty-two-characters"
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine


class APIWorkflow(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        engine.dispose()
        _temp.cleanup()

    def setUp(self):
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.owner = self.account("owner@example.com")
        self.other = self.account("other@example.com")
        self.drive = self.client.post("/api/v1/drives", headers=self.owner, json={"name":"Community drive","date":"2030-01-01T10:00:00Z","venue":"Community Hall","city":"Pune","target_count":2}).json()["data"]["id"]

    def account(self, email, role="organiser"):
        response=self.client.post("/api/v1/auth/register", json={"email":email,"password":"long-password-123","full_name":"Test Organiser","role":role})
        self.assertEqual(response.status_code,200,response.text)
        response=self.client.post("/api/v1/auth/login",json={"email":email,"password":"long-password-123"})
        self.assertEqual(response.status_code,200,response.text)
        return {"Authorization":"Bearer "+response.json()["data"]["access_token"]}

    def register(self, phone="9876543210", consent=True):
        return self.client.post(f"/api/v1/drives/{self.drive}/register",json={"full_name":"Test Donor","phone":phone,"email":"donor@example.com","consent_current_drive":consent,"consent_future_drives":False})

    def test_complete_registration_checkin_and_dashboard(self):
        response=self.register()
        self.assertEqual(response.status_code,201,response.text)
        donor=response.json()["data"]
        headers={"Authorization":"Bearer "+donor["access_token"]}
        self.assertEqual(self.client.post(f"/api/v1/donors/{donor['donor_id']}/signals",headers=headers,json={"signal_type":"confirm"}).status_code,201)
        check=self.client.post(f"/api/v1/checkin/{donor['donor_id']}",headers=self.owner,json={"drive_id":self.drive})
        self.assertEqual(check.status_code,201,check.text)
        stats=self.client.get(f"/api/v1/drives/{self.drive}/dashboard",headers=self.owner).json()["data"]["stats"]
        self.assertEqual(stats["actual_attendance"],1)
        self.assertEqual(stats["confirmed_participants"],1)
        self.assertEqual(self.client.post(f"/api/v1/checkin/{donor['donor_id']}",headers=self.owner,json={"drive_id":self.drive}).status_code,409)

    def test_owner_boundaries(self):
        donor=self.register().json()["data"]["donor_id"]
        for path in ["dashboard","registrations","prediction"]:
            response=self.client.get(f"/api/v1/drives/{self.drive}/{path}",headers=self.other)
            self.assertEqual(response.status_code,403,response.text)
        self.assertEqual(self.client.post(f"/api/v1/checkin/{donor}",headers=self.other,json={"drive_id":self.drive}).status_code,403)
        self.assertEqual(self.client.post("/api/v1/reminders/next",headers=self.other,json={"drive_id":self.drive}).status_code,403)

    def test_unauthenticated_donor_mutation_denied(self):
        donor=self.register().json()["data"]["donor_id"]
        self.assertEqual(self.client.patch(f"/api/v1/donors/{donor}/consent",json={"consent_future_drives":True}).status_code,401)
        self.assertEqual(self.client.post(f"/api/v1/donors/{donor}/signals",json={"signal_type":"confirm"}).status_code,401)
        self.assertEqual(self.client.patch(f"/api/v1/donors/{donor}/consent",headers=self.other,json={"consent_future_drives":True}).status_code,403)

    def test_capacity_and_consent(self):
        self.assertEqual(self.register(consent=False).status_code,422)
        self.assertEqual(self.register().status_code,201)
        self.assertEqual(self.register("9876543211").status_code,201)
        self.assertEqual(self.register("9876543212").status_code,409)

    def test_existing_phone_cannot_be_taken_over(self):
        self.register()
        self.assertEqual(self.register().status_code,401)

    def test_donor_cannot_act_as_staff(self):
        donor=self.register().json()["data"]
        response=self.client.get(f"/api/v1/drives/{self.drive}/dashboard",headers={"Authorization":"Bearer "+donor["access_token"]})
        self.assertEqual(response.status_code,403)

    def test_invalid_inputs_and_login(self):
        self.assertEqual(self.client.post("/api/v1/auth/login",json={"email":"owner@example.com","password":"wrong"}).status_code,401)
        self.assertEqual(self.register("not-a-phone").status_code,422)
        self.assertEqual(self.client.post("/api/v1/drives",headers=self.owner,json={"name":"x","date":"bad","venue":"x","city":"x","target_count":-1}).status_code,422)
        self.assertEqual(self.client.get(f"/api/v1/drives/{self.drive}/dashboard").status_code,401)

    def test_consent_withdrawal_blocks_checkin(self):
        donor=self.register().json()["data"]
        self.assertEqual(self.client.patch(f"/api/v1/donors/{donor['donor_id']}/consent",headers={"Authorization":"Bearer "+donor["access_token"]},json={"consent_current_drive":False}).status_code,200)
        self.assertEqual(self.client.post(f"/api/v1/checkin/{donor['donor_id']}",headers=self.owner,json={"drive_id":self.drive}).status_code,403)

    def test_public_listing_has_no_donor_information(self):
        self.register()
        response=self.client.get("/api/v1/drives")
        self.assertNotIn("donor@example.com",response.text)
        self.assertNotIn("9876543210",response.text)

if __name__=="__main__":unittest.main()
