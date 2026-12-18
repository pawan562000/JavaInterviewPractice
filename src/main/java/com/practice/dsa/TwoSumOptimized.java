package com.practice.dsa;
import java.util.Set;
import java.util.HashSet;

public class TwoSumOptimized {

    public static void main(String args[])
    {
        int arr[] = {2,7,11,15};
        int target=9;
        StringBuilder sb = new StringBuilder();
        Set<Integer> set = new HashSet<>();
        for(int i:arr)
        {
            int complement = target-i;
            if(set.contains(complement)){
                sb.append(complement).append(" ").append(i);
            }
             set.add(i);
            }
          System.out.println(sb.toString());

        }
    }
