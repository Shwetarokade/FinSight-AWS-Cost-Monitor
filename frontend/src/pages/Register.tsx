import { PublicLayout } from "@/components/PublicLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useState, useEffect } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";
import { motion } from "framer-motion";
import { BarChart3, Eye, EyeOff } from "lucide-react";

export default function Register() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    organization: "",
  });

  const [showPass, setShowPass] = useState(false);
  const [loading, setLoading] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState({
    hasUpperCase: false,
    hasLowerCase: false,
    hasNumber: false,
    hasSpecialChar: false,
    hasMinLength: false,
  });

  const { register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const error = params.get("error");

    if (error === "registration_required") {
      toast.error("You're not registered yet. Please create an account.");
      window.history.replaceState({}, document.title, "/register");
    }
  }, [location]);

  // Update password strength indicators
  useEffect(() => {
    setPasswordStrength({
      hasUpperCase: /[A-Z]/.test(form.password),
      hasLowerCase: /[a-z]/.test(form.password),
      hasNumber: /\d/.test(form.password),
      hasSpecialChar: /[!@#$%^&*(),.?":{}|<>]/.test(form.password),
      hasMinLength: form.password.length >= 8,
    });
  }, [form.password]);

  const validateEmail = (email: string): boolean => {
    const emailPattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return emailPattern.test(email);
  };

  const isPasswordStrong = (): boolean => {
    return Object.values(passwordStrength).every((v) => v === true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (
      !form.name.trim() ||
      !form.email.trim() ||
      !form.password.trim() ||
      !form.organization.trim()
    ) {
      toast.error("Please fill in all fields.");
      return;
    }

    // Validate email format
    if (!validateEmail(form.email)) {
      toast.error("Please enter a valid email address.");
      return;
    }

    // Validate password strength
    if (!isPasswordStrong()) {
      toast.error("Password does not meet all requirements.");
      return;
    }

    setLoading(true);

    const result = await register(form.name, form.email, form.password, form.organization);
    setLoading(false);

    if (result.ok) {
      toast.success("Account created successfully! Redirecting to login...");
      setTimeout(() => navigate("/login", { state: { email: form.email } }), 1500);
    } else {
      const errMsg = result.error || "Registration failed. Email may already exist.";
      toast.error(errMsg);
      if (errMsg.toLowerCase().includes("email already") || errMsg.toLowerCase().includes("already registered")) {
        setTimeout(() => navigate("/login", { state: { email: form.email } }), 800);
      }
    }
  };

  return (
    <PublicLayout>
      <section className="section-padding flex items-center justify-center min-h-[70vh]">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="w-full max-w-md"
        >
          <div className="text-center mb-8">
            <BarChart3 className="h-10 w-10 text-primary mx-auto mb-3" />
            <h1 className="text-2xl font-bold">Create your account</h1>
            <p className="text-sm text-muted-foreground mt-1">
              Start monitoring your AWS costs in minutes
            </p>
          </div>

          <form onSubmit={handleSubmit} className="card-elevated-lg p-6 space-y-4">

            {/* Name */}
            <div className="space-y-2">
              <Label htmlFor="name">Full Name</Label>
              <Input
                id="name"
                placeholder="John Doe"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                maxLength={100}
              />
            </div>

            {/* Email */}
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                placeholder="you@company.com"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                maxLength={255}
              />
            </div>

            {/* Password */}
            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <div className="relative">
                <Input
                  id="password"
                  type={showPass ? "text" : "password"}
                  placeholder="Create a strong password"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  maxLength={128}
                />
                <button
                  type="button"
                  onClick={() => setShowPass(!showPass)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground"
                >
                  {showPass ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
              
              {/* Password strength indicators */}
              {form.password && (
                <div className="space-y-1.5 text-xs mt-2">
                  <div className={`flex items-center gap-2 ${passwordStrength.hasMinLength ? 'text-green-600' : 'text-muted-foreground'}`}>
                    <span>{passwordStrength.hasMinLength ? '✓' : '○'}</span>
                    <span>At least 8 characters</span>
                  </div>
                  <div className={`flex items-center gap-2 ${passwordStrength.hasUpperCase ? 'text-green-600' : 'text-muted-foreground'}`}>
                    <span>{passwordStrength.hasUpperCase ? '✓' : '○'}</span>
                    <span>One uppercase letter (A-Z)</span>
                  </div>
                  <div className={`flex items-center gap-2 ${passwordStrength.hasLowerCase ? 'text-green-600' : 'text-muted-foreground'}`}>
                    <span>{passwordStrength.hasLowerCase ? '✓' : '○'}</span>
                    <span>One lowercase letter (a-z)</span>
                  </div>
                  <div className={`flex items-center gap-2 ${passwordStrength.hasNumber ? 'text-green-600' : 'text-muted-foreground'}`}>
                    <span>{passwordStrength.hasNumber ? '✓' : '○'}</span>
                    <span>One number (0-9)</span>
                  </div>
                  <div className={`flex items-center gap-2 ${passwordStrength.hasSpecialChar ? 'text-green-600' : 'text-muted-foreground'}`}>
                    <span>{passwordStrength.hasSpecialChar ? '✓' : '○'}</span>
                    <span>One special character (!@#$%^&*)</span>
                  </div>
                </div>
              )}
            </div>

            {/* Organization */}
            <div className="space-y-2">
              <Label htmlFor="org">Organization Name</Label>
              <Input
                id="org"
                placeholder="Acme Corp"
                value={form.organization}
                onChange={(e) => setForm({ ...form, organization: e.target.value })}
                maxLength={100}
              />
            </div>

            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Creating account..." : "Create Account"}
            </Button>
          </form>

          <p className="text-center text-sm text-muted-foreground mt-4">
            Already have an account?{" "}
            <Link to="/login" className="text-primary hover:underline font-medium">
              Sign in
            </Link>
          </p>
        </motion.div>
      </section>
    </PublicLayout>
  );
}