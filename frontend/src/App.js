import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Alert, AlertDescription } from "./components/ui/alert";
import { Badge } from "./components/ui/badge";
import { Separator } from "./components/ui/separator";
import { TrendingUp, TrendingDown, DollarSign, User, Mail, Edit3, MessageCircle, BarChart3 } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [currentView, setCurrentView] = useState("signup");
  const [user, setUser] = useState(null);
  const [profits, setProfits] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [editingAmount, setEditingAmount] = useState(false);
  const [newAmount, setNewAmount] = useState("");

  // Signup form state
  const [signupData, setSignupData] = useState({
    name: "",
    email: "",
    initial_investment: 1000
  });

  // Login form state
  const [loginEmail, setLoginEmail] = useState("");

  // Coach request state
  const [coachMessage, setCoachMessage] = useState("");
  const [coachRequests, setCoachRequests] = useState([]);

  useEffect(() => {
    if (user) {
      fetchProfits();
      fetchCoachRequests();
    }
  }, [user]);

  const fetchProfits = async () => {
    try {
      const response = await axios.get(`${API}/profits/${user.id}`);
      setProfits(response.data);
    } catch (err) {
      setError("Failed to fetch profit data");
    }
  };

  const fetchCoachRequests = async () => {
    try {
      const response = await axios.get(`${API}/coach-requests/${user.id}`);
      setCoachRequests(response.data);
    } catch (err) {
      console.error("Failed to fetch coach requests", err);
    }
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await axios.post(`${API}/signup`, signupData);
      setUser(response.data);
      setCurrentView("dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Signup failed");
    }
    setLoading(false);
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await axios.post(`${API}/login`, { email: loginEmail });
      setUser(response.data);
      setCurrentView("dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed");
    }
    setLoading(false);
  };

  const updateInvestment = async () => {
    if (!newAmount || isNaN(newAmount) || newAmount <= 0) {
      setError("Please enter a valid amount");
      return;
    }

    setLoading(true);
    try {
      await axios.put(`${API}/investment`, {
        user_id: user.id,
        new_amount: parseFloat(newAmount)
      });
      
      // Update user data and refresh profits
      setUser({ ...user, initial_investment: parseFloat(newAmount) });
      await fetchProfits();
      setEditingAmount(false);
      setNewAmount("");
    } catch (err) {
      setError("Failed to update investment amount");
    }
    setLoading(false);
  };

  const requestCoach = async (e) => {
    e.preventDefault();
    if (!coachMessage.trim()) return;

    setLoading(true);
    try {
      await axios.post(`${API}/coach-request`, {
        user_id: user.id,
        message: coachMessage
      });
      setCoachMessage("");
      await fetchCoachRequests();
    } catch (err) {
      setError("Failed to submit coach request");
    }
    setLoading(false);
  };

  if (currentView === "signup") {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
        <div className="container mx-auto px-4 py-8 flex items-center justify-center min-h-screen">
          <div className="w-full max-w-md">
            <Card className="backdrop-blur-lg bg-white/10 border-white/20 shadow-2xl">
              <CardHeader className="text-center">
                <CardTitle className="text-3xl font-bold text-white mb-2">InvestPro</CardTitle>
                <CardDescription className="text-gray-300">
                  Start your investment journey today
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <form onSubmit={handleSignup} className="space-y-4">
                  <div>
                    <Label htmlFor="name" className="text-white">Full Name</Label>
                    <Input
                      id="name"
                      type="text"
                      value={signupData.name}
                      onChange={(e) => setSignupData({...signupData, name: e.target.value})}
                      className="bg-white/20 border-white/30 text-white placeholder:text-gray-400"
                      placeholder="Enter your full name"
                      required
                    />
                  </div>
                  
                  <div>
                    <Label htmlFor="email" className="text-white">Email Address</Label>
                    <Input
                      id="email"
                      type="email"
                      value={signupData.email}
                      onChange={(e) => setSignupData({...signupData, email: e.target.value})}
                      className="bg-white/20 border-white/30 text-white placeholder:text-gray-400"
                      placeholder="Enter your email"
                      required
                    />
                  </div>

                  <div>
                    <Label htmlFor="investment" className="text-white">Initial Investment ($)</Label>
                    <Input
                      id="investment"
                      type="number"
                      value={signupData.initial_investment}
                      onChange={(e) => setSignupData({...signupData, initial_investment: parseFloat(e.target.value)})}
                      className="bg-white/20 border-white/30 text-white placeholder:text-gray-400"
                      placeholder="1000"
                      min="100"
                      required
                    />
                  </div>

                  {error && (
                    <Alert className="border-red-500 bg-red-500/20">
                      <AlertDescription className="text-red-300">{error}</AlertDescription>
                    </Alert>
                  )}

                  <Button 
                    type="submit" 
                    className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                    disabled={loading}
                  >
                    {loading ? "Creating Account..." : "Start Investing"}
                  </Button>
                </form>

                <div className="text-center">
                  <p className="text-gray-400 text-sm">Already have an account?</p>
                  <Button 
                    variant="ghost" 
                    className="text-blue-400 hover:text-blue-300"
                    onClick={() => setCurrentView("login")}
                  >
                    Sign In
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    );
  }

  if (currentView === "login") {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
        <div className="container mx-auto px-4 py-8 flex items-center justify-center min-h-screen">
          <div className="w-full max-w-md">
            <Card className="backdrop-blur-lg bg-white/10 border-white/20 shadow-2xl">
              <CardHeader className="text-center">
                <CardTitle className="text-3xl font-bold text-white mb-2">Welcome Back</CardTitle>
                <CardDescription className="text-gray-300">
                  Sign in to your investment account
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div>
                    <Label htmlFor="login-email" className="text-white">Email Address</Label>
                    <Input
                      id="login-email"
                      type="email"
                      value={loginEmail}
                      onChange={(e) => setLoginEmail(e.target.value)}
                      className="bg-white/20 border-white/30 text-white placeholder:text-gray-400"
                      placeholder="Enter your email"
                      required
                    />
                  </div>

                  {error && (
                    <Alert className="border-red-500 bg-red-500/20">
                      <AlertDescription className="text-red-300">{error}</AlertDescription>
                    </Alert>
                  )}

                  <Button 
                    type="submit" 
                    className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                    disabled={loading}
                  >
                    {loading ? "Signing In..." : "Sign In"}
                  </Button>
                </form>

                <div className="text-center">
                  <Button 
                    variant="ghost" 
                    className="text-blue-400 hover:text-blue-300"
                    onClick={() => setCurrentView("signup")}
                  >
                    Create New Account
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-gray-900 to-slate-900">
      {/* Header */}
      <div className="bg-black/50 backdrop-blur-sm border-b border-white/10">
        <div className="container mx-auto px-4 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-3">
              <BarChart3 className="text-blue-400" size={28} />
              <h1 className="text-2xl font-bold text-white">InvestPro Dashboard</h1>
            </div>
            <div className="flex items-center space-x-4 text-white">
              <User size={20} />
              <span>{user?.name}</span>
              <Button 
                variant="ghost" 
                size="sm"
                onClick={() => {
                  setUser(null);
                  setCurrentView("signup");
                }}
              >
                Logout
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Portfolio Overview */}
          <div className="lg:col-span-2">
            <Card className="backdrop-blur-lg bg-white/10 border-white/20 shadow-2xl">
              <CardHeader>
                <CardTitle className="text-white text-xl">Portfolio Overview</CardTitle>
                <CardDescription className="text-gray-300">
                  Your investment performance across multiple algorithms
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {profits && (
                  <>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="bg-black/30 p-4 rounded-lg">
                        <div className="flex items-center justify-between">
                          <span className="text-gray-400 text-sm">Current Value</span>
                          <DollarSign className="text-green-400" size={20} />
                        </div>
                        <p className="text-2xl font-bold text-white">${profits.current_value}</p>
                      </div>

                      <div className="bg-black/30 p-4 rounded-lg">
                        <div className="flex items-center justify-between">
                          <span className="text-gray-400 text-sm">Profit/Loss</span>
                          {profits.profit_loss >= 0 ? (
                            <TrendingUp className="text-green-400" size={20} />
                          ) : (
                            <TrendingDown className="text-red-400" size={20} />
                          )}
                        </div>
                        <p className={`text-2xl font-bold ${profits.profit_loss >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                          {profits.profit_loss >= 0 ? '+' : ''}${profits.profit_loss}
                        </p>
                        <p className={`text-sm ${profits.profit_percentage >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                          {profits.profit_percentage >= 0 ? '+' : ''}{profits.profit_percentage}%
                        </p>
                      </div>
                    </div>

                    <Separator className="bg-white/20" />

                    <div className="space-y-4">
                      <h3 className="text-lg font-semibold text-white">Algorithm Breakdown</h3>
                      
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="bg-blue-500/20 p-4 rounded-lg border border-blue-500/30">
                          <h4 className="text-blue-300 font-medium">Market Simulation</h4>
                          <p className="text-xl font-bold text-white">${profits.market_simulation}</p>
                          <p className="text-xs text-blue-200">Realistic market fluctuations</p>
                        </div>

                        <div className="bg-green-500/20 p-4 rounded-lg border border-green-500/30">
                          <h4 className="text-green-300 font-medium">Fixed Return</h4>
                          <p className="text-xl font-bold text-white">${profits.fixed_return}</p>
                          <p className="text-xs text-green-200">7% annual fixed return</p>
                        </div>

                        <div className="bg-purple-500/20 p-4 rounded-lg border border-purple-500/30">
                          <h4 className="text-purple-300 font-medium">Time-Based Growth</h4>
                          <p className="text-xl font-bold text-white">${profits.time_based_return}</p>
                          <p className="text-xs text-purple-200">Accelerating compound returns</p>
                        </div>
                      </div>
                    </div>

                    <div className="bg-black/30 p-4 rounded-lg">
                      <div className="flex items-center justify-between">
                        <span className="text-gray-300">Initial Investment</span>
                        {editingAmount ? (
                          <div className="flex items-center space-x-2">
                            <Input
                              type="number"
                              value={newAmount}
                              onChange={(e) => setNewAmount(e.target.value)}
                              className="w-32 bg-white/20 border-white/30 text-white"
                              placeholder={user.initial_investment.toString()}
                            />
                            <Button size="sm" onClick={updateInvestment} disabled={loading}>
                              Save
                            </Button>
                            <Button size="sm" variant="ghost" onClick={() => setEditingAmount(false)}>
                              Cancel
                            </Button>
                          </div>
                        ) : (
                          <div className="flex items-center space-x-2">
                            <span className="text-xl font-bold text-white">${user.initial_investment}</span>
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() => {
                                setEditingAmount(true);
                                setNewAmount(user.initial_investment.toString());
                              }}
                            >
                              <Edit3 size={16} />
                            </Button>
                          </div>
                        )}
                      </div>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Coach Section */}
          <div>
            <Card className="backdrop-blur-lg bg-white/10 border-white/20 shadow-2xl">
              <CardHeader>
                <CardTitle className="text-white flex items-center">
                  <MessageCircle className="mr-2" size={20} />
                  Request Human Coach
                </CardTitle>
                <CardDescription className="text-gray-300">
                  Get personalized investment guidance
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <form onSubmit={requestCoach} className="space-y-3">
                  <div>
                    <Label className="text-white text-sm">Message to Coach</Label>
                    <textarea
                      value={coachMessage}
                      onChange={(e) => setCoachMessage(e.target.value)}
                      className="w-full p-3 rounded-lg bg-white/20 border-white/30 text-white placeholder:text-gray-400 resize-none"
                      rows="4"
                      placeholder="Describe your investment goals, concerns, or questions..."
                      required
                    />
                  </div>
                  <Button 
                    type="submit" 
                    className="w-full bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-700 hover:to-red-700"
                    disabled={loading}
                  >
                    Request Coach Support
                  </Button>
                </form>

                {coachRequests.length > 0 && (
                  <div className="space-y-3">
                    <Separator className="bg-white/20" />
                    <h4 className="text-white font-medium">Your Requests</h4>
                    <div className="space-y-2 max-h-48 overflow-y-auto">
                      {coachRequests.map((request) => (
                        <div key={request.id} className="bg-black/30 p-3 rounded-lg">
                          <div className="flex justify-between items-start mb-2">
                            <Badge 
                              variant={request.status === 'pending' ? 'secondary' : 'default'}
                              className="text-xs"
                            >
                              {request.status}
                            </Badge>
                            <span className="text-xs text-gray-400">
                              {new Date(request.created_date).toLocaleDateString()}
                            </span>
                          </div>
                          <p className="text-sm text-gray-300">{request.message}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            {error && (
              <Alert className="mt-4 border-red-500 bg-red-500/20">
                <AlertDescription className="text-red-300">{error}</AlertDescription>
              </Alert>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;