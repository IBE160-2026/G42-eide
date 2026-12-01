import { AppStatusProvider } from "../components/AppStatusProvider";
import DemoBanner from "../components/DemoBanner";
import DemoControls from "../components/DemoControls";
import DemoOutcome from "../components/DemoOutcome";
import { DemoProvider } from "../components/DemoProvider";
import ExternalAiNotice from "../components/ExternalAiNotice";
import Logo from "../components/Logo";
import RealControls from "../components/RealControls";
import RealOutcome from "../components/RealOutcome";
import { RealProvider } from "../components/RealProvider";
import StartupCheck from "../components/StartupCheck";
import StatusRegion from "../components/StatusRegion";

export default function Home() {
  return (
    <>
      <header className="app-header">
        <div className="app-header__inner">
          <Logo className="app-header__logo" />
          <h1 id="app-title" tabIndex={-1} className="app-header__title">
            AI Study Buddy
          </h1>
        </div>
      </header>
      <AppStatusProvider>
        <DemoProvider>
          <RealProvider>
            <main className="page">
              <DemoBanner />
              <ExternalAiNotice />
              <section aria-label="Opplasting og innstillinger">
                <DemoControls />
                <RealControls />
              </section>
              <section aria-label="Resultater">
                <StartupCheck />
                <DemoOutcome />
                <RealOutcome />
              </section>
            </main>
          </RealProvider>
        </DemoProvider>
      </AppStatusProvider>
      <StatusRegion />
    </>
  );
}
