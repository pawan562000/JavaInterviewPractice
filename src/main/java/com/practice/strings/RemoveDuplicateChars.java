package com.practice.strings;

import java.util.*;
public class RemoveDuplicateChars
{
    public static void main(String[] args)
    {
        String str="pawan";
        remove(str);
    }
    public static void remove(String str)
    {
        Set<Character> set = new HashSet<>();
        for(int i=0;i<str.length();i++)
        {
            if(set.contains(str.charAt(i)))
            {
                System.out.println(str.charAt(i));
            }
            else
            {
                set.add(str.charAt(i));
            }
        }
        System.out.println(set);
    }
}