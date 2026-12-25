package com.fongmi.android.tv.setting;

import com.github.catvod.utils.Prefers;

import java.util.concurrent.TimeUnit;

public class LiveTimeoutSetting {

    public static final int DEFAULT_SECONDS = 15;
    private static final String KEY = "live_timeout_sec";

    public static int getSeconds() {
        int value = Prefers.getInt(KEY, DEFAULT_SECONDS);
        return value == 5 || value == 10 || value == 15 ? value : DEFAULT_SECONDS;
    }

    public static long getTimeout() {
        return TimeUnit.SECONDS.toMillis(getSeconds());
    }

    public static void putSeconds(int seconds) {
        Prefers.put(KEY, seconds == 5 || seconds == 10 || seconds == 15 ? seconds : DEFAULT_SECONDS);
    }
}
