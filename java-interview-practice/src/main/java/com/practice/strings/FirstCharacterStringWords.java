package com.practice.strings;

import java.util.*;
public class FirstCharacterStringWords {
    public static void main(String args[]) {
        String str = "welcome to java";
        
        String s[]= str.split(" ");
        StringBuilder sb = new StringBuilder();
        for(int i=0;i<s.length;i++) 
        {
            String sn = s[i];
            sb.append(sn.charAt(0));
            //System.out.println(sb);
            System.out.println(sn.charAt(0));
        }
        System.out.println(sb);
    }
}