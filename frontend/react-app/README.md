# UrbanPulse AI - React Application

A modern, responsive React application for intelligent city companion services with Firebase authentication and beautiful UI design.

## 🚀 Features

- **Modern UI Design**: Beautiful, responsive interface with Tailwind CSS
- **Firebase Authentication**: Secure email/password and Google sign-in
- **Real-time Data**: Firebase Firestore integration for real-time updates
- **Personalized Experience**: User interests and preferences system
- **Mobile-First**: Responsive design optimized for all devices
- **Beautiful Color Palette**: Modern gradient-inspired design system
- **Form Validation**: Robust form handling with React Hook Form and Zod
- **Toast Notifications**: User-friendly feedback with React Hot Toast

## 🎨 Design System

### Color Palette
- **Primary**: Blue tones (#0ea5e9) for main actions and branding
- **Secondary**: Purple tones (#d946ef) for accents and highlights  
- **Accent**: Orange tones (#f97316) for warnings and CTAs
- **Grays**: Modern gray scale for text and backgrounds

### Typography
- **Headings**: Space Grotesk font family
- **Body**: Inter font family for excellent readability

## 📦 Tech Stack

- **React 18** - Modern React with hooks
- **Vite** - Lightning fast build tool
- **Firebase** - Authentication and database
- **Tailwind CSS** - Utility-first CSS framework
- **React Router** - Client-side routing
- **React Hook Form** - Performant form handling
- **Zod** - Runtime type validation
- **Lucide React** - Beautiful icon library
- **React Hot Toast** - Notification system

## 🛠️ Installation & Setup

### Prerequisites
- Node.js (v16 or higher)
- npm or yarn
- Firebase project setup

### 1. Clone and Install
```bash
git clone <your-repo-url>
cd react-app
npm install
```

### 2. Environment Setup
Create a `.env` file in the root directory:

```env
# Firebase Configuration
VITE_FIREBASE_API_KEY=your_firebase_api_key
VITE_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your_project_id
VITE_FIREBASE_STORAGE_BUCKET=your_project.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=your_messaging_sender_id
VITE_FIREBASE_APP_ID=your_app_id

# Optional: Additional API Keys
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_api_key
VITE_GEMINI_API_KEY=your_gemini_api_key
```

### 3. Firebase Setup
1. Create a Firebase project at [Firebase Console](https://console.firebase.google.com)
2. Enable Authentication with Email/Password and Google providers
3. Create a Firestore database
4. Copy your Firebase config to the `.env` file

### 4. Start Development Server
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## 📁 Project Structure

```
src/
├── components/           # Reusable UI components
│   ├── ui/              # Base UI components (Button, Input, Card)
│   ├── LoadingSpinner.jsx
│   └── Navbar.jsx
├── contexts/            # React contexts
│   └── AuthContext.jsx  # Authentication context
├── lib/                 # Utilities and configurations
│   └── firebase.js      # Firebase configuration
├── pages/               # Page components
│   ├── HomePage.jsx     # Landing page
│   ├── LoginPage.jsx    # Login form
│   ├── SignupPage.jsx   # Registration form
│   ├── DashboardPage.jsx # Main dashboard
│   ├── ProfilePage.jsx  # User profile & settings
│   └── InterestsPage.jsx # User interests selection
├── App.jsx              # Main app component with routing
├── main.jsx             # App entry point
└── index.css            # Global styles with Tailwind
```

## 🎯 Key Components

### Authentication Context (`AuthContext.jsx`)
Manages user authentication state and provides methods for:
- Email/password authentication
- Google sign-in
- User state management
- Firestore user document creation

### UI Components
- **Button**: Flexible button with variants, sizes, and loading states
- **Input**: Form input with validation, icons, and error handling
- **Card**: Container component with header, content, and hover effects

### Pages
- **HomePage**: Marketing landing page with features and CTAs
- **LoginPage**: Authentication with email/password and Google
- **SignupPage**: User registration with form validation
- **DashboardPage**: Main app interface with AI insights and activities
- **ProfilePage**: User settings and preferences management
- **InterestsPage**: Onboarding flow for user interest selection

## 🔒 Authentication Flow

1. **Public Routes**: Home, Login, Signup (redirect to dashboard if authenticated)
2. **Protected Routes**: Dashboard, Profile, Interests (redirect to login if not authenticated)
3. **User Onboarding**: New users directed to interests page after signup
4. **Persistent Sessions**: Firebase handles session persistence across page reloads

## 🎨 Styling & Theming

### Tailwind Configuration
Custom color palette and design tokens defined in `tailwind.config.js`:
- Extended color system with 50-950 shades
- Custom shadows (soft, medium, strong)
- Animation utilities for smooth interactions
- Typography scale with custom font families

### CSS Architecture
- Utility-first approach with Tailwind CSS
- Component-specific styles using CSS classes
- Responsive design with mobile-first breakpoints
- Dark mode ready (can be easily implemented)

## 🚀 Deployment

### Build for Production
```bash
npm run build
```

### Deploy to Firebase Hosting
```bash
npm install -g firebase-tools
firebase login
firebase init hosting
firebase deploy
```

### Deploy to Vercel
```bash
npm install -g vercel
vercel
```

### Deploy to Netlify
```bash
npm run build
# Upload dist/ folder to Netlify dashboard
```

## 🧪 Development

### Available Scripts
- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

### Code Quality
- ESLint configuration for React
- Proper TypeScript support
- Component organization and naming conventions
- Responsive design principles

## 🔧 Customization

### Adding New Pages
1. Create component in `src/pages/`
2. Add route in `App.jsx`
3. Update navigation in `Navbar.jsx`

### Extending UI Components
Base components in `src/components/ui/` can be extended with additional variants and props.

### Firebase Collections
Current Firestore structure:
```
users/
  {userId}/
    uid: string
    displayName: string
    email: string
    photoURL: string
    interests: array
    createdAt: timestamp
    lastLogin: timestamp
```

## 📱 Mobile Responsiveness

- Mobile-first design approach
- Touch-friendly interface elements
- Responsive navigation with mobile menu
- Optimized for various screen sizes
- Progressive Web App ready

## 🔐 Security

- Firebase security rules implemented
- Client-side route protection
- Input validation and sanitization
- HTTPS only in production
- Environment variable protection

## 🐛 Troubleshooting

### Common Issues
1. **Firebase configuration errors**: Check `.env` file and Firebase console settings
2. **Authentication issues**: Verify Firebase Auth providers are enabled
3. **Build errors**: Ensure all dependencies are installed with `npm install`
4. **Styling issues**: Check Tailwind CSS configuration and imports

### Support
For additional support or questions about the implementation, refer to:
- [Firebase Documentation](https://firebase.google.com/docs)
- [React Documentation](https://reactjs.org/docs)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)

## 📄 License

This project is for educational and demonstration purposes.

---

**Happy coding! 🚀** 