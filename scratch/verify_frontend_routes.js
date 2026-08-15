const http = require('http');

const pages = [
  '/src/pages/LandingPage.jsx',
  '/src/pages/LoginPage.jsx',
  '/src/pages/RegisterPage.jsx',
  '/src/pages/OnboardingPage.jsx',
  '/src/pages/DashboardPage.jsx',
  '/src/pages/AssessmentPage.jsx',
  '/src/pages/LessonsPage.jsx',
  '/src/pages/LessonDetailPage.jsx',
  '/src/pages/VoicePracticePage.jsx',
  '/src/pages/LearningPathPage.jsx',
  '/src/pages/ProgressPage.jsx',
  '/src/pages/ProfilePage.jsx',
  '/src/pages/AdminPanelPage.jsx',
  '/src/pages/ReportsPage.jsx',
  '/src/components/TopBar.jsx',
  '/src/components/Sidebar.jsx',
  '/src/components/AudioRecorder.jsx',
  '/src/components/TutorWidget.jsx',
  '/src/layouts/AppLayout.jsx',
  '/src/layouts/PublicLayout.jsx'
];

async function checkAll() {
  console.log("Checking all frontend modules against Vite dev server...");
  let errors = 0;
  for (const page of pages) {
    await new Promise((resolve) => {
      http.get(`http://localhost:5173${page}`, (res) => {
        if (res.statusCode === 200) {
          console.log(`[OK 200] ${page}`);
        } else {
          console.error(`[FAIL ${res.statusCode}] ${page}`);
          errors++;
        }
        res.resume();
        resolve();
      }).on('error', (e) => {
        console.error(`[ERROR] ${page}:`, e.message);
        errors++;
        resolve();
      });
    });
  }

  if (errors === 0) {
    console.log("\n=======================================================");
    console.log("ALL 20 FRONTEND COMPONENTS & PAGES COMPILED SUCCESSFULLY!");
    console.log("=======================================================");
  } else {
    console.error(`\nEncountered ${errors} errors.`);
    process.exit(1);
  }
}

checkAll();
