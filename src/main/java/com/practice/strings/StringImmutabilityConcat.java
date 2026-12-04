package com.practice.strings;

import java.util.*;
public class StringImmutabilityConcat {
    public static void main(String args[]) {
      
    String s1 = "abc";
    String s2 = "xyz";
    String s3 = new String("pawan");
    s1.concat(s2);
    String s4 = s3.concat(s1);
    System.out.println(s4);
    }
}
 