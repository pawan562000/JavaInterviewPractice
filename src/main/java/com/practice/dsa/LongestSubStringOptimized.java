package com.practice.dsa;
import java.util.*;
public class LongestSubStringOptimized {

    public static void main(String[] args)
    {
        String str = "abcdab";
        int s=0;
        int l=0;
        Map<Character,Integer> map = new HashMap<>();
        for(int r =0;r<str.length();r++)
        {
            Character c = str.charAt(r);
            if(map.containsKey(c))
            { 
                s=Math.max(s, map.get(c)+1);
            }
            map.put(c,r);
            l = Math.max(l, r-s+1);
        }
        System.out.println(l);
    }

}
