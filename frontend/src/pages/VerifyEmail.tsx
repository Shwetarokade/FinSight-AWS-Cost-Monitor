import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { PublicLayout } from "@/components/PublicLayout";
import { Button } from "@/components/ui/button";
import { CheckCircle2, XCircle, Loader2, Mail } from "lucide-react";
import { motion } from "framer-motion";
import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState<"loading" | "success" | "error" | "already_verified">("loading");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const token = searchParams.get("token");

    if (!token) {
      setStatus("error");
      setMessage("Invalid verification link");
      return;
    }

    // Verify email
    axios
      .get(`${API_URL}/auth/verify-email?token=${token}`)
      .then((response) => {
        if (response.data.already_verified) {
          setStatus("already_verified");
          setMessage("Your email is already verified");
        } else {
          setStatus("success");
          setMessage(response.data.message || "Email verified successfully!");
        }
      })
      .catch((error) => {
        setStatus("error");
        setMessage(
          error.response?.data?.detail || "Verification failed. The link may have expired."
        );
      });
  }, [searchParams]);

  return (
    <PublicLayout>
      <section className="section-padding flex items-center justify-center min-h-[70vh]">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="w-full max-w-md"
        >
          <div className="card-elevated-lg p-8 text-center">
            {status === "loading" && (
              <>
                <Loader2 className="h-16 w-16 text-primary mx-auto mb-4 animate-spin" />
                <h1 className="text-2xl font-bold mb-2">Verifying your email...</h1>
                <p className="text-muted-foreground">Please wait a moment</p>
              </>
            )}

            {status === "success" && (
              <>
                <CheckCircle2 className="h-16 w-16 text-green-600 mx-auto mb-4" />
                <h1 className="text-2xl font-bold mb-2 text-green-600">Email Verified!</h1>
                <p className="text-muted-foreground mb-6">{message}</p>
                <Button onClick={() => navigate("/login")} className="w-full">
                  Go to Login
                </Button>
              </>
            )}

            {status === "already_verified" && (
              <>
                <Mail className="h-16 w-16 text-blue-600 mx-auto mb-4" />
                <h1 className="text-2xl font-bold mb-2 text-blue-600">Already Verified</h1>
                <p className="text-muted-foreground mb-6">{message}</p>
                <Button onClick={() => navigate("/login")} className="w-full">
                  Go to Login
                </Button>
              </>
            )}

            {status === "error" && (
              <>
                <XCircle className="h-16 w-16 text-destructive mx-auto mb-4" />
                <h1 className="text-2xl font-bold mb-2 text-destructive">Verification Failed</h1>
                <p className="text-muted-foreground mb-6">{message}</p>
                <div className="space-y-3">
                  <Button onClick={() => navigate("/register")} variant="outline" className="w-full">
                    Register Again
                  </Button>
                  <Button onClick={() => navigate("/login")} variant="ghost" className="w-full">
                    Back to Login
                  </Button>
                </div>
              </>
            )}
          </div>
        </motion.div>
      </section>
    </PublicLayout>
  );
}
