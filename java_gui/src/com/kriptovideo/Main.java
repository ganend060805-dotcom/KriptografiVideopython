package com.kriptovideo;

import com.kriptovideo.gui.VideoCryptoFrame;
import javax.swing.SwingUtilities;
import javax.swing.UIManager;

/**
 * Titik masuk (entry point) aplikasi GUI Java Swing KriptoVideo.
 */
public class Main {
    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {
            // Gunakan Look & Feel default jika sistem theme gagal dimuat.
        }

        SwingUtilities.invokeLater(() -> {
            VideoCryptoFrame frame = new VideoCryptoFrame();
            frame.setVisible(true);
        });
    }
}
