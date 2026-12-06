// src/GreetingScreen.jsx

export default function GreetingScreen({ name }) {
  const hour = new Date().getHours();
  const timeOfDay = hour < 12 ? 'morning' : hour < 18 ? 'afternoon' : 'evening';

  return (
    <div className="aia-greeting">
      <span className="aia-presence" aria-hidden="true" />
      <h1 className="aia-greeting-title">Good {timeOfDay}, {name}</h1>
      <p className="aia-greeting-subtitle">Ask anything to get started</p>
    </div>
  );
}
