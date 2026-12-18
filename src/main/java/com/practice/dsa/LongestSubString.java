package com.practice.dsa;
import java.util.*;

public class LongestSubString {

    public static void main(String[] args)
    {
        String str = "abcdab";
        String longestTillNow ="";
        String longestOverall="";
        Set<Character> set = new HashSet<>();
        for(int i =0;i<str.length();i++)
        {
            Character c = str.charAt(i);
            if(set.contains(c))
            {
                longestTillNow="";
                set.clear();
            }
            set.add(c);
            longestTillNow = longestTillNow +c;
            if(longestTillNow.length()>longestOverall.length())
            {
                longestOverall = longestTillNow;
            }
        }
        System.out.println(longestOverall);
    }
}
