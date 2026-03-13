"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Brain, Shield, Calendar, Zap, Github, ExternalLink } from "lucide-react";
import { cn } from "@/lib/utils";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 bg-background/80 backdrop-blur-md border-b border-border">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
              <span className="text-white text-xs font-black">M</span>
            </div>
            <span className="text-lg font-bold tracking-tight">Momentum</span>
          </div>
          <div className="flex items-center gap-4">
            <Link 
              href="/dashboard" 
              className="px-4 py-2 rounded-lg bg-primary text-primary-foreground font-medium hover:bg-primary/90 transition-colors"
            >
              Try Demo
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm font-medium mb-8">
            <Zap size={16} />
            Built for AWS AIdeas 2026
          </div>
          
          <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6 bg-gradient-to-r from-foreground via-primary to-foreground bg-clip-text text-transparent">
            Your Nervous System Buffer
          </h1>
          
          <p className="text-xl md:text-2xl text-muted-foreground mb-8 max-w-3xl mx-auto leading-relaxed">
            Momentum is the world's first <strong className="text-foreground">neuro-adaptive interface</strong> for the enterprise. 
            It intercepts workplace communication and reformats it to match your cognitive profile.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link 
              href="/dashboard" 
              className="inline-flex items-center gap-2 px-8 py-4 rounded-lg bg-primary text-primary-foreground font-semibold text-lg hover:bg-primary/90 transition-all duration-200 hover:scale-105"
            >
              Try Live Demo
              <ArrowRight size={20} />
            </Link>
            <a 
              href="https://github.com/jawadbhm/Momentum" 
              target="_blank" 
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-8 py-4 rounded-lg border border-border hover:bg-accent transition-colors"
            >
              <Github size={20} />
              View Source
            </a>
          </div>
        </div>
      </section>

      {/* Problem Statement */}
      <section className="py-20 px-6 bg-card/30">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-6">The Problem</h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              For the 20% of knowledge workers with ADHD, Autism, or Dyslexia, vague or aggressive workplace communication 
              causes executive dysfunction and profound burnout.
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 gap-8">
            <div className="p-6 rounded-xl bg-rose-900/10 border border-rose-500/20">
              <div className="text-4xl mb-4">😰</div>
              <h3 className="text-xl font-semibold mb-3 text-rose-400">Cognitive Overload</h3>
              <p className="text-muted-foreground">
                A single "URGENT!!" Slack notification at 4:55 PM isn't just a ping—it's a cortisol spike that can derail your entire day.
              </p>
            </div>
            
            <div className="p-6 rounded-xl bg-amber-900/10 border border-amber-500/20">
              <div className="text-4xl mb-4">🔍</div>
              <h3 className="text-xl font-semibold mb-3 text-amber-400">Hidden Context</h3>
              <p className="text-muted-foreground">
                Brilliant engineers miss deadlines not because they can't code, but because instructions are buried in walls of ambiguous text.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Solution Overview */}
      <section className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-6">Three AI Agents, One Mission</h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Momentum uses specialized AI agents to create an invisible cognitive middleware layer between 
              your communication channels and your mind.
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="p-8 rounded-xl bg-card border border-border hover:border-primary/40 transition-all duration-200 hover:scale-105">
              <div className="w-12 h-12 rounded-lg bg-blue-500/20 flex items-center justify-center mb-6">
                <Brain className="text-blue-400" size={24} />
              </div>
              <h3 className="text-xl font-semibold mb-4">The Decoder</h3>
              <p className="text-muted-foreground mb-4">
                Parses corporate speak into structured data: Action, Context, Hard Deadline. 
                No more hunting through paragraphs for what actually needs to be done.
              </p>
              <div className="text-sm text-blue-400 font-medium">Claude 3 Haiku • Reasoning</div>
            </div>
            
            <div className="p-8 rounded-xl bg-card border border-border hover:border-primary/40 transition-all duration-200 hover:scale-105">
              <div className="w-12 h-12 rounded-lg bg-purple-500/20 flex items-center justify-center mb-6">
                <Shield className="text-purple-400" size={24} />
              </div>
              <h3 className="text-xl font-semibold mb-4">The Diplomat</h3>
              <p className="text-muted-foreground mb-4">
                Detects tone and autonomously drafts professional clarification requests. 
                Preserves your social capital while reducing anxiety.
              </p>
              <div className="text-sm text-purple-400 font-medium">Claude 3 Haiku • Tone Analysis</div>
            </div>
            
            <div className="p-8 rounded-xl bg-card border border-border hover:border-primary/40 transition-all duration-200 hover:scale-105">
              <div className="w-12 h-12 rounded-lg bg-emerald-500/20 flex items-center justify-center mb-6">
                <Calendar className="text-emerald-400" size={24} />
              </div>
              <h3 className="text-xl font-semibold mb-4">The Architect</h3>
              <p className="text-muted-foreground mb-4">
                Decomposes tasks into ≤15-minute work blocks based on your cognitive profile. 
                Automatically syncs to your calendar.
              </p>
              <div className="text-sm text-emerald-400 font-medium">Nova Micro • Speed Critical</div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-20 px-6 bg-card/30">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-6">Built for Neurodiversity</h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Every feature is designed with ADHD, Autism, and cognitive accessibility in mind.
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="p-6 rounded-xl bg-card border border-border">
              <div className="text-3xl mb-3">🛡️</div>
              <h3 className="font-semibold mb-2">ADHD Focus Shield</h3>
              <p className="text-sm text-muted-foreground">Dimming overlay with breathing animation for deep work protection</p>
            </div>
            
            <div className="p-6 rounded-xl bg-card border border-border">
              <div className="text-3xl mb-3">💬</div>
              <h3 className="font-semibold mb-2">Conversation Memory</h3>
              <p className="text-sm text-muted-foreground">Never asks the same clarification twice per thread</p>
            </div>
            
            <div className="p-6 rounded-xl bg-card border border-border">
              <div className="text-3xl mb-3">⚡</div>
              <h3 className="font-semibold mb-2">Real-time Processing</h3>
              <p className="text-sm text-muted-foreground">9-second crisis message transformation demo</p>
            </div>
            
            <div className="p-6 rounded-xl bg-card border border-border">
              <div className="text-3xl mb-3">📅</div>
              <h3 className="font-semibold mb-2">Cognitive Load Aware</h3>
              <p className="text-sm text-muted-foreground">Automatic buffer blocks before deadlines</p>
            </div>
          </div>
        </div>
      </section>

      {/* Architecture */}
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">Serverless Architecture</h2>
          <p className="text-lg text-muted-foreground mb-12 max-w-2xl mx-auto">
            Built entirely on AWS Free Tier with event-driven serverless architecture. 
            Fast, invisible, and $0 infrastructure cost.
          </p>
          
          <div className="grid md:grid-cols-3 gap-8 text-left">
            <div className="p-6 rounded-xl bg-orange-900/10 border border-orange-500/20">
              <h3 className="font-semibold mb-3 text-orange-400">AWS Lambda</h3>
              <p className="text-sm text-muted-foreground">Python 3.12, 128-256MB, 15-60s timeout. Agent orchestration and webhook handling.</p>
            </div>
            
            <div className="p-6 rounded-xl bg-purple-900/10 border border-purple-500/20">
              <h3 className="font-semibold mb-3 text-purple-400">Amazon Bedrock</h3>
              <p className="text-sm text-muted-foreground">Claude 3 Haiku for reasoning, Nova Micro for speed-critical tasks.</p>
            </div>
            
            <div className="p-6 rounded-xl bg-blue-900/10 border border-blue-500/20">
              <h3 className="font-semibold mb-3 text-blue-400">DynamoDB</h3>
              <p className="text-sm text-muted-foreground">Single-table design with TTL for conversation memory and task storage.</p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6 bg-gradient-to-r from-primary/10 via-purple-500/10 to-primary/10">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">Ready to Buffer Your Nervous System?</h2>
          <p className="text-lg text-muted-foreground mb-8 max-w-2xl mx-auto">
            Experience how Momentum transforms hostile workplace communication into calm, structured tasks.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link 
              href="/dashboard" 
              className="inline-flex items-center gap-2 px-8 py-4 rounded-lg bg-primary text-primary-foreground font-semibold text-lg hover:bg-primary/90 transition-all duration-200 hover:scale-105"
            >
              Try Live Demo
              <ArrowRight size={20} />
            </Link>
            <a 
              href="https://momentum-t55p.vercel.app/dashboard" 
              target="_blank" 
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-8 py-4 rounded-lg border border-border hover:bg-accent transition-colors"
            >
              <ExternalLink size={20} />
              View Live App
            </a>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6 border-t border-border">
        <div className="max-w-4xl mx-auto text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <div className="w-6 h-6 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
              <span className="text-white text-xs font-black">M</span>
            </div>
            <span className="font-bold">Momentum</span>
          </div>
          <p className="text-muted-foreground mb-4">
            Built for the 10,000 AIdeas Competition. Powered by AWS.
          </p>
          <div className="flex justify-center gap-6 text-sm text-muted-foreground">
            <a href="https://github.com/jawadbhm/Momentum" target="_blank" rel="noopener noreferrer" className="hover:text-foreground transition-colors">
              GitHub
            </a>
            <Link href="/dashboard" className="hover:text-foreground transition-colors">
              Dashboard
            </Link>
            <span>AWS Free Tier</span>
          </div>
        </div>
      </footer>
    </div>
  );
}