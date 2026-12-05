import Control.Monad
import Data.List
import Data.List.Split
import Data.Maybe
import qualified Data.Char as C
import qualified Data.Map as Map
import qualified Data.Set as Set
import Debug.Trace
import Numeric

------
iread :: String -> Int
iread = read

do2 f g x = (f x, g x)

answer :: (Show a) => (String -> a) -> IO ()
answer f = interact $ (++"\n") . show . f

ord0 c = C.ord c - C.ord 'a'
chr0 i = C.chr (i + C.ord 'a')
incletter c i = chr0 ((ord0 c + i) `mod` 26)

-- splitOn1 a b = fromJust $ stripInfix a b
-- rsplitOn1 a b = fromJust $ stripInfixEnd a b

-- pull out every part of a String that can be read in
-- for some Read a and ignore the rest
readOut :: Read a => String -> [a]
readOut "" = []
readOut s = case reads s of
  [] -> readOut $ tail s
  [(x, s')] -> x : readOut s'
  _ -> error "ambiguous parse"
ireadOut :: String -> [Int]
ireadOut = readOut

traceShow' s = traceShow s s

--------

strop :: (String -> String) -> Int -> Int
strop f n = iread {-$ traceShow'-} $ f $ show n

apply "bksp" = strop $ \s -> if length s == 1 then "0" else take (length s - 1) s
apply "oct" = \n -> iread $ showOct n ""
apply ('*':s) = \n -> iread s * n
apply ('/':s) = \n -> n `div` iread s
apply (f:'-':'>':t:[]) = strop $ map (\c -> if c == f then t else c)
apply a = strop $ \s -> if s == "0" then a else s ++ a

protect f n =
  let n' = f n
  in if n' >= 10000 then n else n'

parse lines = map (protect . apply) $ words $ filter (\c -> c /= '[' && c /= ']') lines

loop ops states new =
  if Set.size states == Set.size states' then states else loop ops states' new'
  where
    new' = Set.difference (Set.fromList (ops <*> Set.toList new)) states
    states' = Set.union states new'


solve ops = sum $ loop ops (Set.fromList [0]) (Set.fromList [0])

main = answer $ solve . parse
