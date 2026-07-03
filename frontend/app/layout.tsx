import type { Metadata } from "next";
import { Geist, Geist_Mono, Sora } from "next/font/google";
import "./globals.css";
import BrandMark from "./components/BrandMark";
import SiteHeader from "./components/SiteHeader";
import TopBar from "./components/TopBar";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });
const sora = Sora({ variable: "--font-sora", subsets: ["latin"], weight: ["600", "700", "800"] });

export const metadata: Metadata = {
  title: "PolicyForge — Policy-to-Code for Payment Integrity",
  description:
    "Turn a written healthcare policy, coding edit, clinical guideline, or contract into an executable, testable rule using NLP, OCR, and large language models.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} ${sora.variable} h-full antialiased`}
    >
      <body className="flex min-h-full flex-col bg-white text-slate-900">
        <a href="#main" className="skip-link">Skip to main content</a>
        <TopBar />
        <SiteHeader />
        {children}
        <footer className="mt-auto border-t border-slate-200 bg-slate-50">
          <div className="mx-auto flex w-full max-w-6xl flex-col gap-2 px-4 py-8 text-sm text-slate-600">
            <div className="text-xl">
              <BrandMark />
            </div>
            <p>Policy-to-Code for payment integrity.</p>
            <p className="text-slate-500">
              AI-generated rules are drafts and require expert review before production use.
            </p>
          </div>
        </footer>
      </body>
    </html>
  );
}
