package com.kriptovideo.gui;

import com.kriptovideo.bridge.PythonCryptoBridge;
import com.kriptovideo.bridge.PythonCryptoBridge.ProcessResult;
import com.kriptovideo.bridge.PythonCryptoBridge.Status;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JComboBox;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import javax.swing.SwingWorker;
import javax.swing.filechooser.FileNameExtensionFilter;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.io.File;

/**
 * Rancangan tampilan awal (GUI) menggunakan Java Swing.
 * Hanya bertanggung jawab atas interaksi pengguna dan menampilkan status proses.
 */
public class VideoCryptoFrame extends JFrame {

    private static final String[] ALGORITHMS = {
        "AES",
        "ChaCha20",
        "AES-CCM",
        "Camellia"
    };

    private final PythonCryptoBridge bridge;

    private JTextField txtFilePath;
    private JButton btnBrowse;
    private JComboBox<String> cmbAlgorithm;
    private JPasswordField txtKey;
    private JCheckBox chkShowKey;
    private JButton btnEncrypt;
    private JButton btnDecrypt;
    private JLabel lblStatus;

    private char defaultEchoChar;

    public VideoCryptoFrame() {
        this.bridge = new PythonCryptoBridge();
        initComponents();
        initListeners();
    }

    private void initComponents() {
        setTitle("KriptoVideo - Enkripsi & Dekripsi File Video");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setMinimumSize(new Dimension(620, 320));
        setLocationRelativeTo(null);

        JPanel rootPanel = new JPanel(new BorderLayout(12, 12));
        rootPanel.setBorder(BorderFactory.createEmptyBorder(16, 16, 16, 16));

        // Header Judul
        JLabel lblHeader = new JLabel("Aplikasi Kriptografi File Video (Java Swing + Python)");
        lblHeader.setFont(new Font("SansSerif", Font.BOLD, 16));
        rootPanel.add(lblHeader, BorderLayout.NORTH);

        // Panel Form Utama
        JPanel formPanel = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(6, 6, 6, 6);
        gbc.fill = GridBagConstraints.HORIZONTAL;

        // Baris 1: File Video + Browse
        gbc.gridx = 0;
        gbc.gridy = 0;
        gbc.weightx = 0.0;
        formPanel.add(new JLabel("File Video:"), gbc);

        txtFilePath = new JTextField();
        txtFilePath.setEditable(false);
        txtFilePath.setToolTipText("Pilih file video (.mp4, .mkv, .avi, .mov) atau file terenkripsi (.enc)");
        gbc.gridx = 1;
        gbc.weightx = 1.0;
        formPanel.add(txtFilePath, gbc);

        btnBrowse = new JButton("Browse...");
        gbc.gridx = 2;
        gbc.weightx = 0.0;
        formPanel.add(btnBrowse, gbc);

        // Baris 2: Pilihan Algoritma Kriptografi
        gbc.gridx = 0;
        gbc.gridy = 1;
        gbc.weightx = 0.0;
        formPanel.add(new JLabel("Algoritma:"), gbc);

        cmbAlgorithm = new JComboBox<>(ALGORITHMS);
        gbc.gridx = 1;
        gbc.gridwidth = 2;
        gbc.weightx = 1.0;
        formPanel.add(cmbAlgorithm, gbc);
        gbc.gridwidth = 1;

        // Baris 3: Input Kunci Enkripsi
        gbc.gridx = 0;
        gbc.gridy = 2;
        gbc.weightx = 0.0;
        formPanel.add(new JLabel("Kunci Enkripsi:"), gbc);

        txtKey = new JPasswordField();
        defaultEchoChar = txtKey.getEchoChar();
        gbc.gridx = 1;
        gbc.weightx = 1.0;
        formPanel.add(txtKey, gbc);

        chkShowKey = new JCheckBox("Tampilkan");
        gbc.gridx = 2;
        gbc.weightx = 0.0;
        formPanel.add(chkShowKey, gbc);

        // Baris 4: Tombol Enkripsi & Dekripsi
        JPanel actionPanel = new JPanel(new FlowLayout(FlowLayout.CENTER, 16, 8));
        btnEncrypt = new JButton("Enkripsi");
        btnDecrypt = new JButton("Dekripsi");
        btnEncrypt.setPreferredSize(new Dimension(130, 34));
        btnDecrypt.setPreferredSize(new Dimension(130, 34));
        actionPanel.add(btnEncrypt);
        actionPanel.add(btnDecrypt);

        gbc.gridx = 0;
        gbc.gridy = 3;
        gbc.gridwidth = 3;
        formPanel.add(actionPanel, gbc);

        rootPanel.add(formPanel, BorderLayout.CENTER);

        // Panel Status Proses
        JPanel statusPanel = new JPanel(new BorderLayout());
        statusPanel.setBorder(BorderFactory.createTitledBorder("Status Proses"));
        lblStatus = new JLabel("Siap. Silakan pilih file video dan masukkan kunci.");
        lblStatus.setBorder(BorderFactory.createEmptyBorder(6, 8, 6, 8));
        statusPanel.add(lblStatus, BorderLayout.CENTER);
        rootPanel.add(statusPanel, BorderLayout.SOUTH);

        setContentPane(rootPanel);
        pack();
    }

    private void initListeners() {
        btnBrowse.addActionListener(e -> chooseFile());

        chkShowKey.addActionListener(e -> {
            if (chkShowKey.isSelected()) {
                txtKey.setEchoChar((char) 0);
            } else {
                txtKey.setEchoChar(defaultEchoChar);
            }
        });

        btnEncrypt.addActionListener(e -> startProcess(true));
        btnDecrypt.addActionListener(e -> startProcess(false));
    }

    private void chooseFile() {
        JFileChooser chooser = new JFileChooser();
        chooser.setDialogTitle("Pilih File Video atau File Terenkripsi (.enc)");
        chooser.setFileFilter(new FileNameExtensionFilter(
            "File Video & Terenkripsi (*.mp4, *.mkv, *.avi, *.mov, *.wmv, *.enc)",
            "mp4", "mkv", "avi", "mov", "wmv", "flv", "webm", "enc"
        ));

        int result = chooser.showOpenDialog(this);
        if (result == JFileChooser.APPROVE_OPTION) {
            File selected = chooser.getSelectedFile();
            txtFilePath.setText(selected.getAbsolutePath());
            updateStatus("File dipilih: " + selected.getName(), new Color(33, 37, 41));
        }
    }

    private void startProcess(boolean isEncrypt) {
        String filePath = txtFilePath.getText().trim();
        String algorithm = (String) cmbAlgorithm.getSelectedItem();
        String key = new String(txtKey.getPassword());

        if (filePath.isEmpty()) {
            updateStatus("Peringatan: Pilih file video terlebih dahulu melalui tombol Browse.", new Color(180, 100, 0));
            return;
        }
        if (key.isEmpty()) {
            updateStatus("Peringatan: Kunci enkripsi tidak boleh kosong.", new Color(180, 100, 0));
            return;
        }

        setControlsEnabled(false);
        String actionName = isEncrypt ? "enkripsi" : "dekripsi";
        updateStatus("Sedang memproses " + actionName + " (" + algorithm + ")...", new Color(0, 90, 180));

        SwingWorker<ProcessResult, Void> worker = new SwingWorker<ProcessResult, Void>() {
            @Override
            protected ProcessResult doInBackground() {
                if (isEncrypt) {
                    return bridge.encryptVideo(algorithm, filePath, key);
                } else {
                    return bridge.decryptVideo(algorithm, filePath, key);
                }
            }

            @Override
            protected void done() {
                setControlsEnabled(true);
                try {
                    ProcessResult result = get();
                    if (result.getStatus() == Status.SUCCESS) {
                        updateStatus("Berhasil: " + result.getMessage(), new Color(20, 120, 45));
                    } else if (result.getStatus() == Status.TODO_PENDING) {
                        updateStatus("Belum Diimplementasikan (TODO): " + result.getMessage(), new Color(165, 95, 0));
                    } else {
                        updateStatus("Gagal: " + result.getMessage(), new Color(185, 28, 28));
                    }
                } catch (Exception ex) {
                    updateStatus("Gagal menjalankan proses: " + ex.getMessage(), new Color(185, 28, 28));
                }
            }
        };
        worker.execute();
    }

    private void setControlsEnabled(boolean enabled) {
        btnBrowse.setEnabled(enabled);
        cmbAlgorithm.setEnabled(enabled);
        txtKey.setEnabled(enabled);
        chkShowKey.setEnabled(enabled);
        btnEncrypt.setEnabled(enabled);
        btnDecrypt.setEnabled(enabled);
    }

    private void updateStatus(String message, Color color) {
        lblStatus.setText("<html>" + escapeHtml(message) + "</html>");
        lblStatus.setForeground(color);
    }

    private String escapeHtml(String text) {
        return text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;");
    }
}
