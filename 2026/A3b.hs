import Control.Monad
import Data.Array
import Data.Ix
import Data.List
import Data.List.Split
import Data.Maybe
import qualified Data.Char as C
import qualified Data.Map as Map
import qualified Data.Set as Set
import Debug.Trace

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


parse lines =
  listArray ((0,0), ((length $ head lines) - 1, (length lines) - 1)) (map (=='#') $ concat lines)
vadd (x, y) (dx, dy) = (x+dx, y+dy)

rotate (x, y) = (-y, x)
rotations v = take 4 $ iterate rotate v

square p v = scanl vadd p (rotations v)


check lines pos = inRange (bounds lines) pos && lines ! pos

test lines pos v =
  all (check lines) $ square pos v

amt lines (x, y) =
  -- I think this is sound but I didn't think that hard about it.
  max (bx - x) (by - y)
  where (_, (bx, by)) = bounds lines

vecs n = map (\i -> (n-i, i)) [0..n-1]

countPos lines pos = length $ filter (test lines pos) $ concatMap vecs [1..amt lines pos]

solve m = sum $ map (countPos m) (range (bounds m))

main = answer $ solve . parse . lines
