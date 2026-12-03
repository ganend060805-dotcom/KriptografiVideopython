package com.kriptovideo.bridge;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

/**
 * Class penghubung (bridge) antara GUI Java Swing dan Python Crypto Engine (cli.py).
 * Memisahkan eksekusi proses eksternal dari kode tampilan GUI.
 */
public class PythonCryptoBridge {

    public enum Status {
        SUCCESS,
        TODO_PENDING,
        ERROR
    }

    public static class ProcessResult {
        private final Status status;
        private final String message;

        public ProcessResult(Status status, String message) {
            this.status = status;
            this.message = message;
        }

        public Status getStatus() {
            return status;
        }

        public String getMessage() {
            return message;
        }
    }

    private final String pythonExecutable;

    public PythonCryptoBridge() {
        this("python");
    }

    public PythonCryptoBridge(String pythonExecutable) {
        this.pythonExecutable = pythonExecutable;
    }

    /**
     * Mencari lokasi python_crypto/cli.py dari working directory saat ini atau parent-nya.
     */
    public Path resolveCliPath() {
        Path direct = Paths.get("python_crypto", "cli.py").toAbsolutePath().normalize();
        if (Files.isRegularFile(direct)) {
            return direct;
        }
        Path parent = Paths.get("..", "python_crypto", "cli.py").toAbsolutePath().normalize();
        if (Files.isRegularFile(parent)) {
            return parent;
        }
        return direct;
    }

    public ProcessResult encryptVideo(String algorithm, String inputPath, String key) {
        return runPythonCli("encrypt", algorithm, inputPath, key);
    }

    public ProcessResult decryptVideo(String algorithm, String inputPath, String key) {
        return runPythonCli("decrypt", algorithm, inputPath, key);
    }

    private ProcessResult runPythonCli(String mode, String algorithm, String inputPath, String key) {
        Path cliPath = resolveCliPath();
        if (!Files.isRegularFile(cliPath)) {
            return new ProcessResult(
                Status.ERROR,
                "Script Python tidak ditemukan di: " + cliPath
            );
        }

        List<String> command = new ArrayList<>();
        command.add(pythonExecutable);
        command.add(cliPath.toString());
        command.add("--mode");
        command.add(mode);
        command.add("--algorithm");
        command.add(algorithm);
        command.add("--input");
        command.add(inputPath);
        command.add("--key");
        command.add(key);

        ProcessBuilder builder = new ProcessBuilder(command);
        File workingDir = cliPath.getParent().toFile();
        builder.directory(workingDir);
        builder.redirectErrorStream(true);

        StringBuilder outputLog = new StringBuilder();
        try {
            Process process = builder.start();
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    if (outputLog.length() > 0) {
                        outputLog.append(" ");
                    }
                    outputLog.append(line.trim());
                }
            }

            int exitCode = process.waitFor();
            String rawMessage = outputLog.toString();

            if (exitCode == 0) {
                return new ProcessResult(Status.SUCCESS, stripPrefix(rawMessage, "SUCCESS|"));
            } else if (exitCode == 2) {
                return new ProcessResult(Status.TODO_PENDING, stripPrefix(rawMessage, "TODO|"));
            } else {
                String msg = rawMessage.isEmpty()
                    ? "Proses gagal dengan kode keluar " + exitCode
                    : stripPrefix(rawMessage, "ERROR|");
                return new ProcessResult(Status.ERROR, msg);
            }
        } catch (IOException e) {
            return new ProcessResult(
                Status.ERROR,
                "Gagal menjalankan Python ('" + pythonExecutable + "'): " + e.getMessage()
            );
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return new ProcessResult(Status.ERROR, "Proses dibatalkan.");
        }
    }

    private String stripPrefix(String text, String prefix) {
        if (text.startsWith(prefix)) {
            return text.substring(prefix.length()).trim();
        }
        return text;
    }
}
