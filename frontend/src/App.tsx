import React, { useState } from "react";
import { BuyerView } from "./components/buyer/BuyerView";
import { MerchantControlCenter } from "./components/merchant/MerchantControlCenter";
import { ShoppingBag, SlidersHorizontal, Sparkles } from "lucide-react";

export function App() {
  const [activeTab, setActiveTab] = useState<"buyer" | "merchant">("buyer");

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      {/* Top Navbar */}
      <header className="border-b border-slate-800 bg-slate-900/60 backdrop-blur sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-sky-500 to-emerald-400 flex items-center justify-center font-black text-slate-950 text-lg shadow-lg shadow-sky-500/20">
              S
            </div>
            <div>
              <span className="font-extrabold text-lg tracking-tight text-white">SELLABLE</span>
              <span className="text-xs text-sky-400 font-mono ml-2">Razorpay AI Buildathon 2026</span>
            </div>
          </div>

          {/* Navigation Toggle */}
          <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800">
            <button
              onClick={() => setActiveTab("buyer")}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === "buyer"
                  ? "bg-sky-600 text-white shadow"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <ShoppingBag className="w-3.5 h-3.5" />
              AI Buyer View (Hero Flow)
            </button>
            <button
              onClick={() => setActiveTab("merchant")}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-semibold transition ${
                activeTab === "merchant"
                  ? "bg-emerald-600 text-white shadow"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              Merchant Control Center
            </button>
          </div>
        </div>
      </header>

      {/* Main Container */}
      <main className="flex-1 py-6">
        {activeTab === "buyer" ? <BuyerView /> : <MerchantControlCenter />}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 py-4 text-center text-xs text-slate-500 font-mono">
        SELLABLE: LLM Proposes. Code Disposes. Razorpay Executes.
      </footer>
    </div>
  );
}

export default App;
